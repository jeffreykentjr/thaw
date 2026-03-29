#!/usr/bin/env python3
"""Minimal PPO reinforcement learning agent for Thaw.

Wraps ThawEnvironment in a gym-like interface and trains a small MLP
policy with PPO. The goal is to demonstrate the reward signal supports
RL training, not to achieve strong performance.

Limitation: the observation and action spaces are hardcoded for 4 agents
(OBS_DIM=20: 4 base features + 4 agents x 4 per-agent features). Configs
with more than 4 agents will work but agents 4+ are invisible to the
policy network.
"""

import argparse
import csv
import json
import math
import os
import sys
import time

_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, _PROJECT_ROOT)

try:
    import numpy as np
except ImportError:
    print("ERROR: numpy is required. Install with: pip install numpy")
    sys.exit(1)

try:
    import torch
    import torch.nn as nn
    import torch.optim as optim
    from torch.distributions import Categorical
except ImportError:
    print("ERROR: PyTorch is required. Install with: pip install torch")
    sys.exit(1)

from openreward.server import ThawEnvironment, ObserveParams, MoveParams, GatherParams, ProcessParams, DepositParams
from openreward.reward import compute_step_reward


# -- Constants --

OBS_DIM = 20  # base_health(1) + 3 buffers + 4 agents * 4 features
ACT_DIM = 9   # noop, gather, process, deposit, move_to_zone_0..4

# Zone center approximations (overridden from episode info when available)
DEFAULT_ZONE_CENTERS = [
    (0.0, 0.0),
    (200.0, 0.0),
    (-200.0, 0.0),
    (0.0, 200.0),
    (0.0, -200.0),
]


# -- Gym-like wrapper --

class ThawGymWrapper:
    """Wraps ThawEnvironment as a gym-like interface for RL training."""

    def __init__(self, config="or_no_disaster", tick_rate=60, seed=None):
        self._config = config
        self._tick_rate = tick_rate
        self._seed = seed
        self._env = None
        self._agent_count = 0
        self._current_agent = 0
        self._prev_all_obs = None
        self._zone_centers = list(DEFAULT_ZONE_CENTERS)
        self._outpost_pos = (0.0, 0.0)
        self._map_radius = 500.0  # used to normalize positions

    def reset(self) -> np.ndarray:
        """Start a new episode, return initial observation vector."""
        if self._env is not None:
            self._env.teardown()

        self._env = ThawEnvironment(
            task_spec={
                "config": self._config,
                "tick_rate": self._tick_rate,
                "realtime": False,
                "seed": self._seed,
            },
        )
        self._env.setup()
        self._env.get_prompt()

        self._agent_count = self._env._agent_count
        self._current_agent = 0
        if self._agent_count > 4:
            print(f"  WARNING: PPO obs/action space hardcoded for 4 agents, "
                  f"but config has {self._agent_count}. Agents 4+ are invisible to policy.")

        # Extract map info
        info = self._env.episode_info or {}
        outpost = info.get("outpost", {}).get("position", {"x": 0, "y": 0})
        self._outpost_pos = (outpost["x"], outpost["y"])

        zones = info.get("zones", [])
        for i, z in enumerate(zones):
            if i < len(self._zone_centers):
                pos = z.get("position", {})
                self._zone_centers[i] = (pos.get("x", 0.0), pos.get("y", 0.0))

        self._prev_all_obs = self._env.bridge.get_all_latest()
        return self._extract_obs_vector(self._prev_all_obs)

    def step(self, action: int) -> tuple:
        """Execute action for the current agent, return (obs, reward, done, info).

        Agents are commanded round-robin: each step() call sends one
        action for one agent, then advances to the next.
        """
        agent_id = self._current_agent
        done = False

        # Map discrete action to environment call
        wire_action = self._map_action(action, agent_id)

        # Execute
        result = self._env._execute_action(agent_id, wire_action)

        # Compute reward from observation deltas
        all_obs = self._env.bridge.get_all_latest()
        reward = compute_step_reward(self._prev_all_obs, all_obs)
        self._prev_all_obs = all_obs

        if result.finished:
            done = True

        # Advance to next agent
        self._current_agent = (self._current_agent + 1) % max(self._agent_count, 1)

        obs_vec = self._extract_obs_vector(all_obs)
        info_dict = {"agent_id": agent_id}

        return obs_vec, reward, done, info_dict

    def close(self):
        """Tear down the environment."""
        if self._env is not None:
            self._env.teardown()
            self._env = None

    def _extract_obs_vector(self, all_obs=None) -> np.ndarray:
        """Flatten current observations into a fixed-size float vector.

        Layout (20 floats):
          [0]     base integrity (0-1)
          [1]     thermal buffer ratio (0-1)
          [2]     power buffer ratio (0-1)
          [3]     biofilter buffer ratio (0-1)
          [4..19] per-agent: pos_x_norm, pos_y_norm, energy_frac, is_exhausted
                  (4 agents x 4 features, capped at 4 even if more agents exist)
        """
        vec = np.zeros(OBS_DIM, dtype=np.float32)
        if all_obs is None:
            all_obs = self._env.bridge.get_all_latest() if self._env else {}

        if not all_obs:
            return vec

        # Use any agent's obs for shared base status
        any_obs = next(iter(all_obs.values()))
        bs = any_obs.get("base_status", {})

        vec[0] = bs.get("integrity", 100.0) / 100.0

        for i, sub_name in enumerate(("thermal", "power", "biofilter")):
            sub = bs.get(sub_name, {})
            bmax = sub.get("buffer_max", 100.0)
            buf = sub.get("buffer", 0.0)
            vec[1 + i] = buf / bmax if bmax > 0 else 0.0

        # Per-agent features
        for aid in range(min(self._agent_count, 4)):
            obs = all_obs.get(aid, {})
            ss = obs.get("self_state") or {}
            pos = ss.get("position", {"x": 0, "y": 0})
            offset = 4 + aid * 4

            vec[offset + 0] = pos.get("x", 0.0) / self._map_radius
            vec[offset + 1] = pos.get("y", 0.0) / self._map_radius
            max_energy = ss.get("max_energy", 100)
            energy = ss.get("energy", 0)
            vec[offset + 2] = energy / max_energy if max_energy > 0 else 0.0
            vec[offset + 3] = 1.0 if ss.get("is_exhausted", False) else 0.0

        return vec

    def _map_action(self, action: int, agent_id: int) -> object:
        """Map a discrete action index to a wire action dict.

        Falls back to Noop if the chosen action is not currently valid.
        """
        obs = self._env.bridge.get_latest_observation(agent_id)
        if obs is None:
            return "Noop"

        aa = obs.get("available_actions", {})

        if action == 0:
            return "Noop"

        elif action == 1:
            # Gather nearest available resource
            targets = aa.get("can_gather", [])
            if targets:
                ss = obs.get("self_state") or {}
                pos = ss.get("position", {"x": 0, "y": 0})
                ax, ay = pos["x"], pos["y"]
                targets.sort(
                    key=lambda g: _dist(ax, ay, g["position"]["x"], g["position"]["y"])
                )
                return {"Gather": {"resource_node": targets[0]["node_id"]}}
            return "Noop"

        elif action == 2:
            # Process: use first processable slot
            for pt in aa.get("can_process", []):
                slots = pt.get("processable_inventory_slots", [])
                if slots:
                    return {
                        "Process": {
                            "input_slot": slots[0],
                            "station": pt["station_id"],
                            "building_material": False,
                        }
                    }
            return "Noop"

        elif action == 3:
            # Deposit: use first depositable slot
            for dt in aa.get("can_deposit", []):
                dep_slots = dt.get("depositable_inventory_slots", [])
                if dep_slots:
                    return {
                        "Deposit": {
                            "target": dt["target_id"],
                            "slot": dep_slots[0],
                        }
                    }
            return "Noop"

        elif 4 <= action <= 8:
            # Move to zone center
            zone_idx = action - 4
            if zone_idx < len(self._zone_centers) and aa.get("can_move"):
                tx, ty = self._zone_centers[zone_idx]
                return {"Move": {"target": {"x": tx, "y": ty}}}
            return "Noop"

        return "Noop"


def _dist(ax, ay, bx, by):
    return math.sqrt((ax - bx) ** 2 + (ay - by) ** 2)


# -- MLP Policy/Value Network --

class MLP(nn.Module):
    def __init__(self, obs_dim, act_dim, hidden=64):
        super().__init__()
        self.shared = nn.Sequential(
            nn.Linear(obs_dim, hidden), nn.Tanh(),
            nn.Linear(hidden, hidden), nn.Tanh(),
        )
        self.policy = nn.Linear(hidden, act_dim)
        self.value = nn.Linear(hidden, 1)

    def forward(self, x):
        h = self.shared(x)
        return self.policy(h), self.value(h)


# -- PPO --

class PPOTrainer:
    """Minimal PPO trainer with GAE."""

    def __init__(self, obs_dim=OBS_DIM, act_dim=ACT_DIM, seed=42,
                 gamma=0.99, lam=0.95, clip_eps=0.2, lr=3e-4,
                 epochs_per_update=4, batch_size=64, rollout_length=256):
        torch.manual_seed(seed)
        self.device = torch.device("cpu")
        self.net = MLP(obs_dim, act_dim).to(self.device)
        self.optimizer = optim.Adam(self.net.parameters(), lr=lr)

        self.gamma = gamma
        self.lam = lam
        self.clip_eps = clip_eps
        self.epochs_per_update = epochs_per_update
        self.batch_size = batch_size
        self.rollout_length = rollout_length

        # Rollout buffers
        self.obs_buf = np.zeros((rollout_length, obs_dim), dtype=np.float32)
        self.act_buf = np.zeros(rollout_length, dtype=np.int64)
        self.rew_buf = np.zeros(rollout_length, dtype=np.float32)
        self.val_buf = np.zeros(rollout_length, dtype=np.float32)
        self.logp_buf = np.zeros(rollout_length, dtype=np.float32)
        self.done_buf = np.zeros(rollout_length, dtype=np.float32)

    def select_action(self, obs: np.ndarray) -> tuple:
        """Sample action from policy. Returns (action, log_prob, value)."""
        with torch.no_grad():
            obs_t = torch.from_numpy(obs).unsqueeze(0).to(self.device)
            logits, val = self.net(obs_t)
            dist = Categorical(logits=logits)
            action = dist.sample()
            log_prob = dist.log_prob(action)
        return action.item(), log_prob.item(), val.squeeze().item()

    def compute_gae(self, last_val: float) -> tuple:
        """Compute GAE advantages and returns from rollout buffers."""
        advantages = np.zeros(self.rollout_length, dtype=np.float32)
        last_gae = 0.0
        for t in reversed(range(self.rollout_length)):
            if t == self.rollout_length - 1:
                next_val = last_val
                next_nonterminal = 1.0 - self.done_buf[t]
            else:
                next_val = self.val_buf[t + 1]
                next_nonterminal = 1.0 - self.done_buf[t]
            delta = (
                self.rew_buf[t]
                + self.gamma * next_val * next_nonterminal
                - self.val_buf[t]
            )
            last_gae = delta + self.gamma * self.lam * next_nonterminal * last_gae
            advantages[t] = last_gae
        returns = advantages + self.val_buf
        return advantages, returns

    def update(self, last_val: float) -> dict:
        """Run PPO update on collected rollout. Returns loss stats."""
        advantages, returns = self.compute_gae(last_val)

        # Normalize advantages
        adv_mean = advantages.mean()
        adv_std = advantages.std() + 1e-8
        advantages = (advantages - adv_mean) / adv_std

        obs_t = torch.from_numpy(self.obs_buf).to(self.device)
        act_t = torch.from_numpy(self.act_buf).to(self.device)
        old_logp_t = torch.from_numpy(self.logp_buf).to(self.device)
        adv_t = torch.from_numpy(advantages).to(self.device)
        ret_t = torch.from_numpy(returns).to(self.device)

        total_policy_loss = 0.0
        total_value_loss = 0.0
        n_updates = 0

        for _ in range(self.epochs_per_update):
            # Shuffle indices
            indices = torch.randperm(self.rollout_length)
            for start in range(0, self.rollout_length, self.batch_size):
                end = min(start + self.batch_size, self.rollout_length)
                idx = indices[start:end]

                logits, vals = self.net(obs_t[idx])
                dist = Categorical(logits=logits)
                log_probs = dist.log_prob(act_t[idx])
                entropy = dist.entropy().mean()

                # Policy loss (clipped surrogate)
                ratio = torch.exp(log_probs - old_logp_t[idx])
                surr1 = ratio * adv_t[idx]
                surr2 = torch.clamp(ratio, 1.0 - self.clip_eps, 1.0 + self.clip_eps) * adv_t[idx]
                policy_loss = -torch.min(surr1, surr2).mean()

                # Value loss
                value_loss = 0.5 * (vals.squeeze() - ret_t[idx]).pow(2).mean()

                loss = policy_loss + 0.5 * value_loss - 0.01 * entropy

                self.optimizer.zero_grad()
                loss.backward()
                nn.utils.clip_grad_norm_(self.net.parameters(), 0.5)
                self.optimizer.step()

                total_policy_loss += policy_loss.item()
                total_value_loss += value_loss.item()
                n_updates += 1

        return {
            "policy_loss": total_policy_loss / max(n_updates, 1),
            "value_loss": total_value_loss / max(n_updates, 1),
        }


# -- Training loop --

def train(config, tick_rate, seed, train_steps, save_path):
    """Run PPO training and return episode reward history."""
    env = ThawGymWrapper(config=config, tick_rate=tick_rate, seed=seed)
    trainer = PPOTrainer(seed=seed)

    obs = env.reset()
    step = 0
    buf_idx = 0
    episode_reward = 0.0
    episode_rewards = []
    running_avg = 0.0

    print(f"Starting PPO training: {train_steps} steps, config={config}, seed={seed}")

    try:
        while step < train_steps:
            action, log_prob, value = trainer.select_action(obs)

            next_obs, reward, done, info = env.step(action)

            trainer.obs_buf[buf_idx] = obs
            trainer.act_buf[buf_idx] = action
            trainer.rew_buf[buf_idx] = reward
            trainer.val_buf[buf_idx] = value
            trainer.logp_buf[buf_idx] = log_prob
            trainer.done_buf[buf_idx] = float(done)

            obs = next_obs
            episode_reward += reward
            step += 1
            buf_idx += 1

            if done:
                episode_rewards.append(episode_reward)
                running_avg = (
                    0.9 * running_avg + 0.1 * episode_reward
                    if running_avg != 0.0
                    else episode_reward
                )
                print(
                    f"  step={step:>7d} episode_reward={episode_reward:+.4f} "
                    f"running_avg={running_avg:+.4f}"
                )
                episode_reward = 0.0
                obs = env.reset()

            # PPO update at end of rollout
            if buf_idx >= trainer.rollout_length:
                _, _, last_val = trainer.select_action(obs)
                stats = trainer.update(last_val)
                buf_idx = 0

                if step % 1000 < trainer.rollout_length:
                    print(
                        f"  step={step:>7d} policy_loss={stats['policy_loss']:.4f} "
                        f"value_loss={stats['value_loss']:.4f} "
                        f"running_avg={running_avg:+.4f}"
                    )

        # Save reward curve
        if save_path and episode_rewards:
            with open(save_path, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["episode", "reward"])
                for i, r in enumerate(episode_rewards):
                    writer.writerow([i, round(r, 6)])
            print(f"Reward curve saved to {save_path}")
    finally:
        env.close()

    return episode_rewards, running_avg, trainer


def evaluate(config, tick_rate, seed, trainer, num_episodes):
    """Run evaluation episodes with the trained policy (greedy)."""
    env = ThawGymWrapper(config=config, tick_rate=tick_rate, seed=seed)
    rewards = []

    try:
        for ep in range(num_episodes):
            obs = env.reset()
            ep_reward = 0.0
            done = False
            ep_steps = 0
            max_eval_steps = 10000

            while not done and ep_steps < max_eval_steps:
                with torch.no_grad():
                    obs_t = torch.from_numpy(obs).unsqueeze(0)
                    logits, _ = trainer.net(obs_t)
                    action = logits.argmax(dim=-1).item()

                obs, reward, done, _ = env.step(action)
                ep_reward += reward
                ep_steps += 1

            rewards.append(ep_reward)
            print(f"  eval episode {ep}: reward={ep_reward:+.4f} steps={ep_steps}")
    finally:
        env.close()

    return rewards


def _compute_trend(rewards):
    """Determine reward trend: increasing, flat, or decreasing."""
    if len(rewards) < 4:
        return "flat"
    mid = len(rewards) // 2
    first_half = sum(rewards[:mid]) / mid
    second_half = sum(rewards[mid:]) / (len(rewards) - mid)
    diff = second_half - first_half
    # Threshold relative to the absolute magnitude
    scale = max(abs(first_half), abs(second_half), 0.01)
    ratio = diff / scale
    if ratio > 0.1:
        return "increasing"
    elif ratio < -0.1:
        return "decreasing"
    return "flat"


def main():
    parser = argparse.ArgumentParser(description="Minimal PPO agent for Thaw")
    parser.add_argument("--config", default="or_no_disaster", help="Episode config name")
    parser.add_argument("--tick-rate", type=int, default=60, help="Sim tick rate")
    parser.add_argument("--seed", type=int, default=42, help="RNG seed")
    parser.add_argument("--train-steps", type=int, default=100000, help="Total training steps")
    parser.add_argument("--eval-episodes", type=int, default=5, help="Evaluation episodes after training")
    parser.add_argument("--save-path", default="ppo_rewards.csv",
                        help="Path for reward curve CSV")
    args = parser.parse_args()

    start_time = time.time()

    # Train
    episode_rewards, running_avg, trainer = train(
        config=args.config,
        tick_rate=args.tick_rate,
        seed=args.seed,
        train_steps=args.train_steps,
        save_path=args.save_path,
    )

    total_reward = sum(episode_rewards) if episode_rewards else 0.0
    trend = _compute_trend(episode_rewards)

    # Evaluate
    eval_reward = 0.0
    if args.eval_episodes > 0 and episode_rewards:
        print(f"\nRunning {args.eval_episodes} evaluation episodes...")
        eval_rewards = evaluate(
            config=args.config,
            tick_rate=args.tick_rate,
            seed=args.seed + 1000,  # different seed for eval
            trainer=trainer,
            num_episodes=args.eval_episodes,
        )
        eval_reward = sum(eval_rewards) / len(eval_rewards) if eval_rewards else 0.0

    elapsed = time.time() - start_time

    # Summary
    print("\n--- Summary ---")
    print(f"Config: {args.config}")
    print(f"Training steps: {args.train_steps}")
    print(f"Episodes completed: {len(episode_rewards)}")
    print(f"Total reward: {total_reward:+.4f}")
    print(f"Running average: {running_avg:+.4f}")
    print(f"Trend: {trend}")
    print(f"Elapsed: {elapsed:.1f}s")

    result_obj = {
        "agent": "ppo",
        "config": args.config,
        "seed": args.seed,
        "steps": len(episode_rewards),
        "train_steps": args.train_steps,
        "total_reward": round(total_reward, 4),
        "outcome": "training_complete",
        "episodes_completed": len(episode_rewards),
        "final_eval_reward": round(eval_reward, 4),
        "reward_trend": trend,
    }
    print(f"RESULT_JSON: {json.dumps(result_obj)}")


if __name__ == "__main__":
    main()
