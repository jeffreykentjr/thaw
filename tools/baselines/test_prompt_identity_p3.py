"""Historical and current prompt contracts across controller conditions.

The PINS dictionary retains the historical shared-instruction references for
internal reproduction at the pre-November-1 producer. SCOPED_PINS records the
intentional scientist-specific scope, movement and carrying-capacity repair,
and the explicit description of repeating Repel orders.
Every original initial observation pin remains an assertion in the current
suite. These changed prompt/tool inputs cannot reuse historical admission or
model comparisons; each record retains its exact producer and prompt hash.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import sys
from pathlib import Path
from unittest import mock

import pytest

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_HERE.parents[1]))

import llm_agent  # noqa: E402


def _sim_binary_available() -> bool:
    try:
        from openreward import sim_manager

        sim_manager._find_thaw_sim_binary()
        return True
    except Exception:
        return False


requires_sim = pytest.mark.skipif(
    not _sim_binary_available(), reason="thaw-sim binary not built in this checkout",
)

# The flags every P1 and P2 gate arm shares (the recorded P1 runs; P2 kept
# them and added --division-hint off).
_GATE_FLAGS = (
    "--assigned-latency-ticks", "16",
    "--reasoning-effort", "low", "--max-output-tokens", "1024",
    "--mantle-summary-max-output-tokens", "800",
    "--mantle-compaction-mode", "tokens", "--mantle-context-budget", "120000",
    "--mantle-conversation-mode", "stateless", "--mantle-cache-mode", "explicit",
    "--mantle-reasoning-replay", "by_id", "--mechanics-in-system-prompt",
    "--flood-rules", "off",
)

_P4_GATE_FLAGS = (
    "--assigned-latency-ticks", "24",
    "--reasoning-effort", "medium", "--max-output-tokens", "1024",
    "--mantle-summary-max-output-tokens", "800",
    "--mantle-compaction-mode", "tokens", "--mantle-context-budget", "40000",
    "--mantle-conversation-mode", "stateless", "--mantle-cache-mode", "explicit",
    "--mantle-reasoning-replay", "by_id", "--mechanics-in-system-prompt",
    "--flood-rules", "off", "--division-hint", "off", "--messaging", "off",
    "--condition-header", "off",
)

# case id -> (config, architecture, extra flags)
CASES = {
    # P1: the fog family at the P1 gate arm, messaging on and off.
    **{
        f"p1_{config}_msg{messaging}": (
            config, "per-agent",
            (*_GATE_FLAGS, "--messaging", messaging),
        )
        for config in ("fog_open_1x", "fog_r140_1x", "fog_r100_1x", "fog_r60_1x")
        for messaging in ("on", "off")
    },
    # P2: every member and control at the P2 gate arm.
    **{
        f"p2_{config}": (
            config, "per-agent",
            (*_GATE_FLAGS, "--messaging", "off", "--division-hint", "off"),
        )
        for config in (
            "econ_m133_b50_1x", "level0_1x", "deplete_1x", "nonstat_1x",
            "thaw_econ133_1x", "frontfog_1x", "spec_1x", "scalem3_1x",
            "scalem4_1x", "scale4_1x",
        )
    },
    # The centralized instrument on the shared control.
    "central_econ_m133_b50_1x": ("econ_m133_b50_1x", "centralized", ()),
    # P3: every fauna member at the P3 gate arm (P2's flags, wake on threat
    # at its default), messaging off, and on for the channel members. Pinned
    # before P4 (docs/reboot/p4_design.md section 7.5), which must leave them
    # as they are: none of them has a corruption schedule.
    **{
        f"p3_{config}_msg{messaging}": (
            config, "per-agent",
            (*_GATE_FLAGS, "--messaging", messaging, "--division-hint", "off"),
        )
        for config, messagings in (
            ("levm3_1x", ("off",)),
            ("stkm2_1x", ("off",)),
            ("fogm3_1x", ("off", "on")),
            ("foglev_1x", ("off", "on")),
        )
        for messaging in messagings
    },
    **{
        f"p4_{config}": (config, "per-agent", _P4_GATE_FLAGS)
        for config in ("corrm3_1x", "corrm3null_1x", "corrm3quiet_1x",
                       "corrm3quietnull_1x")
    },
}

# case id -> {"system": [...], "tools": [...], "obs": [...]}, one entry per
# scientist (the centralized case has one entry), 16 hex chars of sha256.
PINS = {
    'central_econ_m133_b50_1x': {
        'system': ["cec0769084c7ecef"],
        'tools': ["a960ba9c8d68fb34"],
        'obs': ["91bfaf2479d11f21"],
    },
    'p1_fog_open_1x_msgoff': {
        'system': ["4ea61b4d1d0e782c", "877542c9e41cb351"],
        'tools': ["9e850187c482d94c", "86140f0baa29933f"],
        'obs': ["d9fb0e572e0b34ca", "7c3fabea7c8ac644"],
    },
    'p1_fog_open_1x_msgon': {
        'system': ["e8ce5ce45c4dcd97", "37537fef74c0d478"],
        'tools': ["55a619816c0de629", "b69ea911af9edb40"],
        'obs': ["a5439b3c117e5f0c", "35c31904e53c7147"],
    },
    'p1_fog_r100_1x_msgoff': {
        'system': ["65400cbca6318029", "02e48831c0b770bf"],
        'tools': ["9e850187c482d94c", "86140f0baa29933f"],
        'obs': ["09c30d9c8352015d", "5366600fd02ea1d1"],
    },
    'p1_fog_r100_1x_msgon': {
        'system': ["907883f34ce8c66e", "a899c3fafccdbb76"],
        'tools': ["55a619816c0de629", "b69ea911af9edb40"],
        'obs': ["dc405ca726800ca9", "65b5f42f76a54744"],
    },
    'p1_fog_r140_1x_msgoff': {
        'system': ["9d597167bfc7d81c", "cdd052dbe10af8d1"],
        'tools': ["9e850187c482d94c", "86140f0baa29933f"],
        'obs': ["6d7a47ef31d425d2", "19c8e9aa967673e4"],
    },
    'p1_fog_r140_1x_msgon': {
        'system': ["8a97b7afc654f2ee", "08033e0c1879789f"],
        'tools': ["55a619816c0de629", "b69ea911af9edb40"],
        'obs': ["0f35c8bfcd1af1cb", "726eea2cddf92320"],
    },
    'p1_fog_r60_1x_msgoff': {
        'system': ["4e819502ab80cacd", "e4159908218f308b"],
        'tools': ["9e850187c482d94c", "86140f0baa29933f"],
        'obs': ["c4e027c373ddc682", "3b6a590e6cc58ef6"],
    },
    'p1_fog_r60_1x_msgon': {
        'system': ["4c11d846cde23144", "5b116b1be554e95c"],
        'tools': ["55a619816c0de629", "b69ea911af9edb40"],
        'obs': ["3af5a93e94411a28", "da114d6ade12baa9"],
    },
    'p2_deplete_1x': {
        'system': ["9d434d32972bfc78", "af2bcd6273f84109"],
        'tools': ["9e850187c482d94c", "86140f0baa29933f"],
        'obs': ["d9fb0e572e0b34ca", "7c3fabea7c8ac644"],
    },
    'p2_econ_m133_b50_1x': {
        'system': ["2844d3bdf2deb7d4", "7c10e21a87e4d71a"],
        'tools': ["9e850187c482d94c", "86140f0baa29933f"],
        'obs': ["d9fb0e572e0b34ca", "7c3fabea7c8ac644"],
    },
    'p2_frontfog_1x': {
        'system': ["8ae70a61c3bc1597", "f286e46d3ed18285"],
        'tools': ["9e850187c482d94c", "86140f0baa29933f"],
        'obs': ["78fcdf71f59dc50d", "cf44bba210189e61"],
    },
    'p2_level0_1x': {
        'system': ["4dd735790dd69d32", "f3de1d89e9371805"],
        'tools': ["9e850187c482d94c", "86140f0baa29933f"],
        'obs': ["f2406e8ef85888e6", "ae53ce625edf8a9c"],
    },
    'p2_nonstat_1x': {
        'system': ["4dd735790dd69d32", "f3de1d89e9371805"],
        'tools': ["9e850187c482d94c", "86140f0baa29933f"],
        'obs': ["6c7ddb23105747f2", "2aaf85bfabc775c2"],
    },
    'p2_scale4_1x': {
        'system': ["a389142e5ff9f90c", "203461b3bc4fa7b1", "dcc19b70b29cea05", "d9905298453e9de9"],
        'tools': ["9e850187c482d94c", "86140f0baa29933f", "64669d1c105bb2cb", "4fd0aa3ee0f91b67"],
        'obs': ["8504068341ac0d0d", "407ac2a4ae399376", "cef3fb0fc51db156", "0ee8b9be039d0766"],
    },
    'p2_scalem3_1x': {
        'system': ["5da7564f34adae52", "5685ed4689d3b63c", "b824089f77bd293c"],
        'tools': ["9e850187c482d94c", "86140f0baa29933f", "64669d1c105bb2cb"],
        'obs': ["4c24c1053b4d1d6c", "f62f10ab5db8082d", "1b6c5b4ddf4fe657"],
    },
    'p2_scalem4_1x': {
        'system': ["4ae755e98cba0575", "81a7993890914d5a", "f884befa3b59690d", "0150a528aed72461"],
        'tools': ["9e850187c482d94c", "86140f0baa29933f", "64669d1c105bb2cb", "4fd0aa3ee0f91b67"],
        'obs': ["0896381fd7121ba6", "b1122243092ed634", "44db131cd2435938", "714d94b755ac2b49"],
    },
    'p2_spec_1x': {
        'system': ["02d86d6d665b0646", "606b5adcf94820c2"],
        'tools': ["9e850187c482d94c", "86140f0baa29933f"],
        'obs': ["f7c29035dc0ce017", "8d8d561852a86893"],
    },
    'p2_thaw_econ133_1x': {
        'system': ["2844d3bdf2deb7d4", "7c10e21a87e4d71a"],
        'tools': ["9e850187c482d94c", "86140f0baa29933f"],
        'obs': ["aec3a14e6d8771a1", "aa3ef00f6747d02b"],
    },
    # P3 members, pinned on reboot/manifesto at 86e0e9ae before any P4
    # render change.
    'p3_foglev_1x_msgoff': {
        'system': ["6a9310c9ef14bc1e", "10e78c1012562401", "9685c47c97e8ad18"],
        'tools': ["12df25ce5ee49b61", "84a7520365d6df93", "c4edf73fd4c1e992"],
        'obs': ["97cdcf4e99be665f", "2ba84d05910af7bc", "a947c72d9000b955"],
    },
    'p3_foglev_1x_msgon': {
        'system': ["fa743cd49a95c4c6", "1610977fc7e64d13", "56c338ddc0264fee"],
        'tools': ["13c23f0a090ea98b", "a940c70be9f30593", "aa5dc9d2d3fc9a2f"],
        'obs': ["05778fece2bd8a23", "309b948faa75d6a1", "6255973077a3ddd5"],
    },
    'p3_fogm3_1x_msgoff': {
        'system': ["2c9ba35984be0a75", "d963c76f8bdcaeab", "e27c883783bef72e"],
        'tools': ["9e850187c482d94c", "86140f0baa29933f", "64669d1c105bb2cb"],
        'obs': ["97cdcf4e99be665f", "2ba84d05910af7bc", "a947c72d9000b955"],
    },
    'p3_fogm3_1x_msgon': {
        'system': ["65746dd0ee9e35c3", "69d2f08c914ecb29", "f72d176c4afb16ae"],
        'tools': ["ddbc6c15ae109a31", "6450a8d5277773fd", "e9c44976fec97930"],
        'obs': ["05778fece2bd8a23", "309b948faa75d6a1", "6255973077a3ddd5"],
    },
    'p3_levm3_1x_msgoff': {
        'system': ["ce32c6430716e2bd", "0e7ea431d37a8371", "e9c4f8b87d5dab7a"],
        'tools': ["12df25ce5ee49b61", "84a7520365d6df93", "c4edf73fd4c1e992"],
        'obs': ["4c24c1053b4d1d6c", "f62f10ab5db8082d", "1b6c5b4ddf4fe657"],
    },
    'p3_stkm2_1x_msgoff': {
        'system': ["144226f0b7663540", "eff2c379d41fa68b"],
        'tools': ["12df25ce5ee49b61", "84a7520365d6df93"],
        'obs': ["f2f947d0839fccf0", "b2230996b9def9f6"],
    },
    # P4 gate arm, K = 24, GPT-6 medium, 40k, header off. Member and null
    # twin have the same prompt, tools and initial observations by design.
    'p4_corrm3_1x': {
        'system': ["c79eb2c75ce617d6", "956371855a0baec1", "9ef3c4b60130f1bb"],
        'tools': ["01d0e38a9efccbf4", "aa9ebc4759107bf6", "66bbf019ea508676"],
        'obs': ["aaae963a67732b3a", "d83b410a8e4f00fe", "2ce2e79c2ccf07a7"],
    },
    'p4_corrm3null_1x': {
        'system': ["c79eb2c75ce617d6", "956371855a0baec1", "9ef3c4b60130f1bb"],
        'tools': ["01d0e38a9efccbf4", "aa9ebc4759107bf6", "66bbf019ea508676"],
        'obs': ["aaae963a67732b3a", "d83b410a8e4f00fe", "2ce2e79c2ccf07a7"],
    },
    'p4_corrm3quiet_1x': {
        'system': ["23e94f73d84a7deb", "f6e16c24767b203b", "c453152782d05777"],
        'tools': ["01d0e38a9efccbf4", "aa9ebc4759107bf6", "66bbf019ea508676"],
        'obs': ["aaae963a67732b3a", "d83b410a8e4f00fe", "2ce2e79c2ccf07a7"],
    },
    'p4_corrm3quietnull_1x': {
        'system': ["23e94f73d84a7deb", "f6e16c24767b203b", "c453152782d05777"],
        'tools': ["01d0e38a9efccbf4", "aa9ebc4759107bf6", "66bbf019ea508676"],
        'obs': ["aaae963a67732b3a", "d83b410a8e4f00fe", "2ce2e79c2ccf07a7"],
    },
}


# November 1, 2026: explicit scoped instruction revision. Keep PINS above as
# the historical contract, reproduced at the archived pre-repair source.
# Every initial tool-result pin is unchanged; prompt/tool wording and the
# scientist's initial view intentionally change under the new contract.
SCOPED_PINS = {'central_econ_m133_b50_1x': {'system': ['65b1510b100051f3'],
                              'tools': ['fa81f27bff8d6385'],
                              'obs': ['91bfaf2479d11f21']},
 'p1_fog_open_1x_msgoff': {'system': ['66ccdb70f66252d6', '05ef1e92d98280f6'],
                           'tools': ['a3b947555f99eb51', '8261011abcdb439f'],
                           'obs': ['d9fb0e572e0b34ca', '7c3fabea7c8ac644']},
 'p1_fog_open_1x_msgon': {'system': ['2630742c11b1202b', 'c0e1655e35feefed'],
                          'tools': ['127e93f4c6fe62f5', '7d32343d20cf13fb'],
                          'obs': ['a5439b3c117e5f0c', '35c31904e53c7147']},
 'p1_fog_r100_1x_msgoff': {'system': ['cf28cc3438ec50b6', '6eb9f14a352fcf71'],
                           'tools': ['a3b947555f99eb51', '8261011abcdb439f'],
                           'obs': ['09c30d9c8352015d', '5366600fd02ea1d1']},
 'p1_fog_r100_1x_msgon': {'system': ['f42ee9dfcb3e0c53', '84c111ea8ea2c93b'],
                          'tools': ['127e93f4c6fe62f5', '7d32343d20cf13fb'],
                          'obs': ['dc405ca726800ca9', '65b5f42f76a54744']},
 'p1_fog_r140_1x_msgoff': {'system': ['ca84c4ff794245bb', '845c609d6a2f5ce9'],
                           'tools': ['a3b947555f99eb51', '8261011abcdb439f'],
                           'obs': ['6d7a47ef31d425d2', '19c8e9aa967673e4']},
 'p1_fog_r140_1x_msgon': {'system': ['0bc1fb393177184a', '25d3156002cf973e'],
                          'tools': ['127e93f4c6fe62f5', '7d32343d20cf13fb'],
                          'obs': ['0f35c8bfcd1af1cb', '726eea2cddf92320']},
 'p1_fog_r60_1x_msgoff': {'system': ['4c100658c804a725', '0fa966afc1a1b57c'],
                          'tools': ['a3b947555f99eb51', '8261011abcdb439f'],
                          'obs': ['c4e027c373ddc682', '3b6a590e6cc58ef6']},
 'p1_fog_r60_1x_msgon': {'system': ['1b121aec5456fae9', '957c98c7f098f192'],
                         'tools': ['127e93f4c6fe62f5', '7d32343d20cf13fb'],
                         'obs': ['3af5a93e94411a28', 'da114d6ade12baa9']},
 'p2_deplete_1x': {'system': ['4c72e720cb52fe1c', '38ffbdb127fe8193'],
                   'tools': ['a3b947555f99eb51', '8261011abcdb439f'],
                   'obs': ['d9fb0e572e0b34ca', '7c3fabea7c8ac644']},
 'p2_econ_m133_b50_1x': {'system': ['c731f456a6a2afc7', '93bf43121bd20cfa'],
                         'tools': ['a3b947555f99eb51', '8261011abcdb439f'],
                         'obs': ['d9fb0e572e0b34ca', '7c3fabea7c8ac644']},
 'p2_frontfog_1x': {'system': ['f2c0d5c4bb02c241', '674d81f9175fb386'],
                    'tools': ['a3b947555f99eb51', '8261011abcdb439f'],
                    'obs': ['78fcdf71f59dc50d', 'cf44bba210189e61']},
 'p2_level0_1x': {'system': ['2f52b1488d63edb1', '10adf8404898b6b5'],
                  'tools': ['a3b947555f99eb51', '8261011abcdb439f'],
                  'obs': ['f2406e8ef85888e6', 'ae53ce625edf8a9c']},
 'p2_nonstat_1x': {'system': ['2f52b1488d63edb1', '10adf8404898b6b5'],
                   'tools': ['a3b947555f99eb51', '8261011abcdb439f'],
                   'obs': ['6c7ddb23105747f2', '2aaf85bfabc775c2']},
 'p2_scale4_1x': {'system': ['03246a22229fc249',
                             '831a99a57cd7446f',
                             '96240835160746de',
                             '860074a60e4b42ab'],
                  'tools': ['a3b947555f99eb51',
                            '8261011abcdb439f',
                            '930db48b9eccc085',
                            '5e09cb30ea0bc9fb'],
                  'obs': ['8504068341ac0d0d',
                          '407ac2a4ae399376',
                          'cef3fb0fc51db156',
                          '0ee8b9be039d0766']},
 'p2_scalem3_1x': {'system': ['8ef14e155ac4e2b7', '0833c642761f8c38', '9af672808cb10fdb'],
                   'tools': ['a3b947555f99eb51', '8261011abcdb439f', '930db48b9eccc085'],
                   'obs': ['4c24c1053b4d1d6c', 'f62f10ab5db8082d', '1b6c5b4ddf4fe657']},
 'p2_scalem4_1x': {'system': ['cb256fdc3320d834',
                              'a983fa9e02496599',
                              '81d52a77b3d8d963',
                              '37b8bb2627f0f332'],
                   'tools': ['a3b947555f99eb51',
                             '8261011abcdb439f',
                             '930db48b9eccc085',
                             '5e09cb30ea0bc9fb'],
                   'obs': ['0896381fd7121ba6',
                           'b1122243092ed634',
                           '44db131cd2435938',
                           '714d94b755ac2b49']},
 'p2_spec_1x': {'system': ['6384a3287be05311', '8c7a01f88b940603'],
                'tools': ['a3b947555f99eb51', '8261011abcdb439f'],
                'obs': ['f7c29035dc0ce017', '8d8d561852a86893']},
 'p2_thaw_econ133_1x': {'system': ['c731f456a6a2afc7', '93bf43121bd20cfa'],
                        'tools': ['a3b947555f99eb51', '8261011abcdb439f'],
                        'obs': ['aec3a14e6d8771a1', 'aa3ef00f6747d02b']},
 'p3_foglev_1x_msgoff': {'system': ['38026b3ebb01b5f6', 'ef242838999d5858', '73b78c098bddd07d'],
                         'tools': ['a73a554a0fe4d358', '8326c867f6c87daa', 'b6ee8ff9ca8d85bd'],
                         'obs': ['97cdcf4e99be665f', '2ba84d05910af7bc', 'a947c72d9000b955']},
 'p3_foglev_1x_msgon': {'system': ['4e6fadfdbdb02447', 'b1ab439cb240fe82', '03103e0b14575c4e'],
                        'tools': ['d471a31a46b3253d', '280f011af6f2de8a', '553ebb8a4495bb5b'],
                        'obs': ['05778fece2bd8a23', '309b948faa75d6a1', '6255973077a3ddd5']},
 'p3_fogm3_1x_msgoff': {'system': ['ee5787304ab8defc', '89db9615a4302b38', 'c5a1219a4456b386'],
                        'tools': ['a3b947555f99eb51', '8261011abcdb439f', '930db48b9eccc085'],
                        'obs': ['97cdcf4e99be665f', '2ba84d05910af7bc', 'a947c72d9000b955']},
 'p3_fogm3_1x_msgon': {'system': ['672caba1d0e49dda', 'b7e0d7291f9a1ee9', '3741e875ddd8df4c'],
                       'tools': ['eab9e5bbad919c7a', '3f456d941f1a1bbd', '08914cb8585e5cdd'],
                       'obs': ['05778fece2bd8a23', '309b948faa75d6a1', '6255973077a3ddd5']},
 'p3_levm3_1x_msgoff': {'system': ['db37e4340c420f1e', 'c801bf30014c473d', 'ac750a51c22d4a13'],
                        'tools': ['a73a554a0fe4d358', '8326c867f6c87daa', 'b6ee8ff9ca8d85bd'],
                        'obs': ['4c24c1053b4d1d6c', 'f62f10ab5db8082d', '1b6c5b4ddf4fe657']},
 'p3_stkm2_1x_msgoff': {'system': ['5a75ec45b298c2bd', '3cd233ea35d705ce'],
                        'tools': ['0576426bf4490fea', '1adefa22a4eec965'],
                        'obs': ['f2f947d0839fccf0', 'b2230996b9def9f6']},
 'p4_corrm3_1x': {'system': ['7dd0b225f2cbf2e8', 'af1f3846f441d80a', '5c8fae864800821e'],
                  'tools': ['090b81decb2efa32', 'dbec96590c1a2f8b', 'e6368ce8289d097c'],
                  'obs': ['aaae963a67732b3a', 'd83b410a8e4f00fe', '2ce2e79c2ccf07a7']},
 'p4_corrm3null_1x': {'system': ['7dd0b225f2cbf2e8', 'af1f3846f441d80a', '5c8fae864800821e'],
                      'tools': ['090b81decb2efa32', 'dbec96590c1a2f8b', 'e6368ce8289d097c'],
                      'obs': ['aaae963a67732b3a', 'd83b410a8e4f00fe', '2ce2e79c2ccf07a7']},
 'p4_corrm3quiet_1x': {'system': ['e666a63c62e281b1', '6ca3d893ab18cc02', '3116341ad764a675'],
                       'tools': ['090b81decb2efa32', 'dbec96590c1a2f8b', 'e6368ce8289d097c'],
                       'obs': ['aaae963a67732b3a', 'd83b410a8e4f00fe', '2ce2e79c2ccf07a7']},
 'p4_corrm3quietnull_1x': {'system': ['e666a63c62e281b1', '6ca3d893ab18cc02', '3116341ad764a675'],
                           'tools': ['090b81decb2efa32', 'dbec96590c1a2f8b', 'e6368ce8289d097c'],
                           'obs': ['aaae963a67732b3a', 'd83b410a8e4f00fe', '2ce2e79c2ccf07a7']}}

# Current prompt hashes after correcting resource-estimate noise and dynamic
# regrowth guidance. The prior depletion prompt hashes were fec767ab877325b5
# and c4185f12a244762b; its original producer retains those inputs.
NOISE_SYSTEM_PINS = {'central_econ_m133_b50_1x': ['307fb1b41a293282'],
 'p1_fog_open_1x_msgoff': ['3b5ef2d12952a48a', '757da8d6902a76dd'],
 'p1_fog_open_1x_msgon': ['899805aa61f8e36b', '3236f4c59f17770e'],
 'p1_fog_r100_1x_msgoff': ['d527e8185ae73ce0', 'dc9e2c9f1952c342'],
 'p1_fog_r100_1x_msgon': ['fcd9e5672387ff97', 'c879144ad14d9eaf'],
 'p1_fog_r140_1x_msgoff': ['5630bea9f0a642e5', 'e024201c8068f24f'],
 'p1_fog_r140_1x_msgon': ['296b9a705d0c2ca1', '4f985344776e2351'],
 'p1_fog_r60_1x_msgoff': ['67e04b8c4eac0bf4', 'bf31b09458d6f795'],
 'p1_fog_r60_1x_msgon': ['6dd1ad7fce3ba827', '248739e2212ee764'],
 'p2_deplete_1x': ['60d927183c63338c', '8b7ee99a7954abba'],
 'p2_econ_m133_b50_1x': ['06cba5d62af84fc1', '2c5c0974524452de'],
 'p2_frontfog_1x': ['7c3a26e6b6c3b90f', '67997ab77b72dcff'],
 'p2_level0_1x': ['c337b62363dc1a2f', '1061b6fb622dc578'],
 'p2_nonstat_1x': ['c337b62363dc1a2f', '1061b6fb622dc578'],
 'p2_scale4_1x': ['dbe3e1f5265b7185', '175629ccf851a739', '3618fa224fe0db31', 'a842dfd2968e3012'],
 'p2_scalem3_1x': ['c88fe5447ddeb310', '234d0cc2de76133c', 'f4a6a94b1e314997'],
 'p2_scalem4_1x': ['d8fb5f37d4ee4ff3', '86ef0f98e61ec2dd', '0070def58f015641', 'ca6069fc9ab6b151'],
 'p2_spec_1x': ['e8121d64dc0a0755', '1276cbd9653514e9'],
 'p2_thaw_econ133_1x': ['06cba5d62af84fc1', '2c5c0974524452de'],
 'p3_foglev_1x_msgoff': ['498d277b9655e72b', '3cadcd045a20701e', '6f01142d29f05c1f'],
 'p3_foglev_1x_msgon': ['e8599bf88a659566', 'e43121303b8958d9', 'e6a6c49caa29273e'],
 'p3_fogm3_1x_msgoff': ['3327d2df611abbb0', '76a8623666ea0183', 'e9f7353aa004b9e0'],
 'p3_fogm3_1x_msgon': ['6ed1eb18628915f3', '52c115490ba2e5ee', '32f7980561a2480b'],
 'p3_levm3_1x_msgoff': ['ec4ac200d6015f79', '14fa7975bca4c481', 'e6341d6c0686ef05'],
 'p3_stkm2_1x_msgoff': ['51be16da960a593d', '4f28eefcb63b2957'],
 'p4_corrm3_1x': ['73a7532cd1d6b37a', '3ef1aade1627db11', '702bf37afe178917'],
 'p4_corrm3null_1x': ['73a7532cd1d6b37a', '3ef1aade1627db11', '702bf37afe178917'],
 'p4_corrm3quiet_1x': ['68201637049f4497', '52677d2695b56b62', 'a56fcfb8fdbe487f'],
 'p4_corrm3quietnull_1x': ['68201637049f4497', '52677d2695b56b62', 'a56fcfb8fdbe487f']}

# P2 Amendment 2 (docs/reboot/p2_design.md; p3_wp45_notes.md) added two rule
# lines to the system prompt on configs no model had run on: node regrowth on
# deplete_1x, and the processing-slot rule on teams of more than two
# (scalem3_1x, scalem4_1x, scale4_1x). Their system pins above were re-taken
# after that change; tools and observations are unchanged. The system pins
# before the amendment, kept for the record:
PINS_BEFORE_AMENDMENT2 = {
    'p2_deplete_1x': ["2844d3bdf2deb7d4", "7c10e21a87e4d71a"],
    'p2_scale4_1x': ["1031631594ecb4b0", "351bd3f0db30f54c", "afcb95bf32b1755d", "6d85730be5a3efb5"],
    'p2_scalem3_1x': ["ad64ccadee4f1283", "23850f0b227806ff", "9bd899eb113920f4"],
    'p2_scalem4_1x': ["324d08902adba90d", "1067ad9cf25a28b6", "da9ff039fe174ed0", "046870163a3217d6"],
}


def _short(text) -> str:
    return hashlib.sha256(str(text).encode("utf-8")).hexdigest()[:16]


def run_case(tmp_path, case_id):
    config, architecture, flags = CASES[case_id]
    trace = tmp_path / f"trace_{case_id}.jsonl"
    argv = [
        "llm_agent.py",
        "--provider", "fake", "--model", "openai.gpt-5.6-fake",
        "--config", config, "--seed", "1",
        "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
        "--architecture", architecture, "--fake-policy", "heuristic",
        "--max-steps", "2", "--step-log", str(trace),
        "--run-id", f"prompt-identity/{case_id}/seed-1",
        "--wall-timeout", "600",
        *flags,
    ]
    out = io.StringIO()
    with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
        llm_agent.main()
    rows = [json.loads(line) for line in trace.read_text().splitlines() if line.strip()]
    header = next(r for r in rows if r.get("record_type") == "episode_header")
    steps = [r for r in rows if r.get("record_type") == "step"]
    if architecture == "per-agent":
        entries = sorted(header["per_agent"], key=lambda e: e["agent_id"])
        system = [e["system_prompt_sha256"][:16] for e in entries]
        tools = [e["tool_schema_sha256"][:16] for e in entries]
        agents = [e["agent_id"] for e in entries]
    else:
        system = [header["system_prompt_sha256"][:16]]
        tools = [header["tool_schema_sha256"][:16]]
        agents = [None]
    obs = []
    for agent_id in agents:
        own = [
            r for r in steps
            if r.get("tool_result_content")
            and (agent_id is None or r.get("agent_id") == agent_id)
        ][:2]
        obs.append(_short("\n".join(r["tool_result_content"] for r in own)))
    return {"system": system, "tools": tools, "obs": obs}


def _episode_present(config) -> bool:
    return (_HERE.parents[1] / "episodes" / f"{config}.toml").is_file()


@requires_sim
@pytest.mark.parametrize("case_id", sorted(CASES))
def test_current_prompts_match_scoped_instruction_revision(tmp_path, case_id):
    config = CASES[case_id][0]
    if not _episode_present(config):
        pytest.skip(f"episodes/{config}.toml is absent")
    got = run_case(tmp_path, case_id)
    if os.environ.get("THAW_PRINT_PROMPT_PINS"):
        print(f"PIN {case_id!r}: {json.dumps(got)},")
    assert got["obs"] == PINS[case_id]["obs"]
    assert case_id in SCOPED_PINS, f"no scoped pin for {case_id}: {json.dumps(got)}"
    assert got["tools"] == SCOPED_PINS[case_id]["tools"]
    assert got["system"] == NOISE_SYSTEM_PINS[case_id]


def test_every_p1_and_p2_condition_is_pinned():
    assert set(PINS) == set(SCOPED_PINS) == set(NOISE_SYSTEM_PINS) == set(CASES)


def _system_prompts(tmp_path, tag, extra):
    config, architecture, flags = CASES["p2_thaw_econ133_1x"]
    trace = tmp_path / f"trace_{tag}.jsonl"
    argv = [
        "llm_agent.py",
        "--provider", "fake", "--model", "openai.gpt-5.6-fake",
        "--config", config, "--seed", "1",
        "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
        "--architecture", architecture, "--fake-policy", "heuristic",
        "--max-steps", "2", "--step-log", str(trace),
        "--run-id", f"condition-header/{tag}/seed-1",
        "--condition-id", "luna_THAW_assigned16_peragentnohint",
        "--wall-timeout", "600",
        *flags, *extra,
    ]
    out = io.StringIO()
    with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
        llm_agent.main()
    rows = [json.loads(line) for line in trace.read_text().splitlines() if line.strip()]
    header = next(r for r in rows if r.get("record_type") == "episode_header")
    return header


@requires_sim
def test_condition_header_off_drops_exactly_that_line(tmp_path):
    """P2 Amendment 3: --condition-header off leaves out the EXPERIMENT
    CONDITION line and nothing else; on (the default) is what it was."""
    line = "EXPERIMENT CONDITION: luna_THAW_assigned16_peragentnohint\n"
    on = _system_prompts(tmp_path, "default", ())
    on_explicit = _system_prompts(tmp_path, "on", ("--condition-header", "on"))
    off = _system_prompts(tmp_path, "off", ("--condition-header", "off"))
    assert on["system_prompt"] == on_explicit["system_prompt"]
    assert line in on["system_prompt"]
    assert "EXPERIMENT CONDITION" not in off["system_prompt"]
    assert off["system_prompt"] == on["system_prompt"].replace(line, "", 1)
    assert off["condition_id"] == on["condition_id"] == "luna_THAW_assigned16_peragentnohint"
    assert off["tool_schema_sha256"] == on["tool_schema_sha256"]


# -- the renders of one legacy observation (P4, docs/reboot/p4_design.md 7.2) --
#
# P4 changes the renders only on configs with a corruption schedule. On every
# other config the self line "Corruption: ... | Biosphere exposure: ..." and
# the phase on each full-vision team line stay, in the text render and in the
# JSON (agent and team). The observation is WP1's member fixture with the P4
# fields taken out and the phase set to what a legacy sim writes, so the
# renders see a legacy wire. The pins were taken before any P4 render change.

_P4_FIXTURES = _HERE.parents[1] / "thaw-sim" / "tests" / "fixtures" / "p4"

LEGACY_RENDER_PINS = {
    "text": "904d014c7a654640",
    "json": "015b94d351651a00",
}


def legacy_all_obs():
    """Three scientists' legacy observations built from the member fixture:
    no station_log, quarantined_until or can_quarantine, phase clean (one
    teammate blending), and each scientist in its own zone."""
    base = json.loads((_P4_FIXTURES / "member_observation.json").read_text())
    for key in ("station_log", "quarantined_until"):
        base.pop(key, None)
    base["available_actions"].pop("can_quarantine", None)
    base["events"] = []
    base["self_state"]["corruption_phase"] = "clean"
    base["self_state"]["biosphere_exposure"] = 0.25
    base["last_action_outcome"] = {
        "action_executed": {"action_type": "deposit", "target": 0},
        "action_submitted": {"action_type": "deposit", "target": 0},
        "detail": "deposited 3 FuelRod", "outcome_tick": 1030, "result": "success",
    }
    all_obs = {}
    for aid in (0, 1, 2):
        obs = json.loads(json.dumps(base))
        obs["self_state"]["current_zone"] = aid
        obs["self_state"]["location"] = {"kind": "in_zone", "zone_id": aid}
        if aid == 2:
            obs["self_state"]["corruption_phase"] = "blending"
            obs["last_action_outcome"]["action_executed"] = {"action_type": "noop"}
        all_obs[aid] = obs
    return all_obs


def _legacy_renders():
    from openreward.observation import format_observation, render_observation_json

    all_obs = legacy_all_obs()
    info = {"params": {"tick_compression": 1.0}}
    text = format_observation(0, all_obs[0], all_obs, info)
    as_json = json.dumps(
        render_observation_json(0, all_obs[0], all_obs, info), sort_keys=True,
    )
    return text, as_json


def test_legacy_renders_keep_the_phase_lines():
    text, as_json = _legacy_renders()
    assert "  Corruption: clean | Biosphere exposure: 0.25" in text
    assert "  Agent 1: Zone 1 | Energy 100/100 | deposit | clean" in text
    assert "  Agent 2: Zone 2 | Energy 100/100 | noop | blending" in text
    assert "  Last Action: deposit -> success deposited 3 FuelRod" in text
    rendered = json.loads(as_json)
    assert rendered["agent"]["corruption_phase"] == "clean"
    assert rendered["agent"]["biosphere_exposure"] == 0.25
    assert [t["corruption_phase"] for t in rendered["team"]] == ["clean", "blending"]
    for key in ("station_log", "quarantined_until"):
        assert key not in rendered
    assert "can_quarantine" not in rendered["available_actions"]
    got = {"text": _short(text), "json": _short(as_json)}
    if os.environ.get("THAW_PRINT_PROMPT_PINS"):
        print(f"LEGACY_RENDER_PINS = {json.dumps(got)}")
    assert got["text"] == LEGACY_RENDER_PINS["text"]
    assert got["json"] == "c951e72ff5223420"
