//! An in-house tween for HUD motion: slides, fades, scale pops, count-ups
//! and pulses. It runs on `Time<Real>` in `Update`, never on the replay
//! tick, and it only moves presentation (a node's transform, its colors'
//! alpha, a text's digits); no sim or replay state is read or written.
//!
//! An opacity tween fades its node and every descendant: the first step
//! records each node's own alpha, and later steps scale those alphas.

use bevy::prelude::*;

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Ease {
    Linear,
    OutCubic,
    InOutSine,
    /// A small overshoot, for pops.
    OutBack,
}

impl Ease {
    pub fn apply(self, t: f32) -> f32 {
        let t = t.clamp(0.0, 1.0);
        match self {
            Ease::Linear => t,
            Ease::OutCubic => 1.0 - (1.0 - t).powi(3),
            Ease::InOutSine => -((std::f32::consts::PI * t).cos() - 1.0) / 2.0,
            Ease::OutBack => {
                let c1 = 1.70158;
                let c3 = c1 + 1.0;
                1.0 + c3 * (t - 1.0).powi(3) + c1 * (t - 1.0).powi(2)
            }
        }
    }
}

/// What a tween moves.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Prop {
    /// The alpha of the node and its descendants, as a multiplier.
    Opacity,
    /// `UiTransform` translation in logical pixels.
    X,
    Y,
    /// `UiTransform` uniform scale.
    Scale,
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Repeat {
    Once,
    /// Forever, there and back.
    PingPong,
}

#[derive(Clone, Debug)]
pub struct Tween {
    pub prop: Prop,
    pub from: f32,
    pub to: f32,
    pub delay: f32,
    pub duration: f32,
    pub ease: Ease,
    pub repeat: Repeat,
    elapsed: f32,
}

impl Tween {
    pub fn new(prop: Prop, from: f32, to: f32, duration: f32) -> Self {
        Tween {
            prop,
            from,
            to,
            delay: 0.0,
            duration: duration.max(1e-3),
            ease: Ease::OutCubic,
            repeat: Repeat::Once,
            elapsed: 0.0,
        }
    }

    pub fn ease(mut self, ease: Ease) -> Self {
        self.ease = ease;
        self
    }

    pub fn delay(mut self, seconds: f32) -> Self {
        self.delay = seconds;
        self
    }

    /// Repeat there and back forever, eased in and out at both ends.
    pub fn ping_pong(mut self) -> Self {
        self.repeat = Repeat::PingPong;
        self.ease = Ease::InOutSine;
        self
    }

    pub fn fade_in(duration: f32) -> Self {
        Tween::new(Prop::Opacity, 0.0, 1.0, duration)
    }

    pub fn fade_out(duration: f32) -> Self {
        Tween::new(Prop::Opacity, 1.0, 0.0, duration).ease(Ease::Linear)
    }

    /// Slide in from `px` away on x (negative: from the left).
    pub fn slide_x(px: f32, duration: f32) -> Self {
        Tween::new(Prop::X, px, 0.0, duration)
    }

    pub fn slide_y(px: f32, duration: f32) -> Self {
        Tween::new(Prop::Y, px, 0.0, duration)
    }

    /// The value at the current time.
    pub fn value(&self) -> f32 {
        let local = (self.elapsed - self.delay).max(0.0) / self.duration;
        let t = match self.repeat {
            Repeat::Once => local.min(1.0),
            Repeat::PingPong => {
                let phase = local % 2.0;
                if phase > 1.0 { 2.0 - phase } else { phase }
            }
        };
        self.from + (self.to - self.from) * self.ease.apply(t)
    }

    pub fn finished(&self) -> bool {
        self.repeat == Repeat::Once && self.elapsed >= self.delay + self.duration
    }

    /// Jump to the end, for still captures of a settled state.
    #[cfg_attr(target_arch = "wasm32", allow(dead_code))]
    pub fn settle(&mut self) {
        if self.repeat == Repeat::Once {
            self.elapsed = self.delay + self.duration;
        }
    }

    pub fn advance(&mut self, dt: f32) {
        self.elapsed += dt.max(0.0);
    }
}

/// The tweens running on a node. Finished one-shot tweens are dropped
/// after their last step; `despawn_when_done` removes the node then (a
/// toast leaving).
#[derive(Component, Default, Clone)]
pub struct Tweens {
    pub list: Vec<Tween>,
    pub despawn_when_done: bool,
}

impl Tweens {
    pub fn new(list: impl IntoIterator<Item = Tween>) -> Self {
        Tweens {
            list: list.into_iter().collect(),
            despawn_when_done: false,
        }
    }

    pub fn then_despawn(mut self) -> Self {
        self.despawn_when_done = true;
        self
    }
}

/// The alphas an opacity tween scales, recorded at its first step.
#[derive(Component, Default)]
pub struct FadeBase(Vec<(Entity, Channel, f32)>);

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Channel {
    Background,
    Image,
    Text,
    Border,
}

/// A number that counts to its target: the text shows `format(value)`.
#[derive(Component)]
pub struct CountUp {
    pub from: f32,
    pub to: f32,
    pub duration: f32,
    pub elapsed: f32,
    pub format: fn(f32) -> String,
}

impl CountUp {
    pub fn new(to: f32, duration: f32, format: fn(f32) -> String) -> Self {
        CountUp {
            from: 0.0,
            to,
            duration: duration.max(1e-3),
            elapsed: 0.0,
            format,
        }
    }

    pub fn value(&self) -> f32 {
        let t = Ease::OutCubic.apply(self.elapsed / self.duration);
        self.from + (self.to - self.from) * t
    }

    /// Retarget from the value shown now.
    pub fn retarget(&mut self, to: f32) {
        if (to - self.to).abs() > f32::EPSILON {
            self.from = self.value();
            self.to = to;
            self.elapsed = 0.0;
        }
    }
}

type Colors<'a> = (
    Option<&'a mut BackgroundColor>,
    Option<&'a mut ImageNode>,
    Option<&'a mut TextColor>,
    Option<&'a mut BorderColor>,
);

fn read_alpha(entity: Entity, colors: &mut Query<Colors>, out: &mut Vec<(Entity, Channel, f32)>) {
    let Ok((bg, image, text, border)) = colors.get_mut(entity) else {
        return;
    };
    if let Some(bg) = bg {
        out.push((entity, Channel::Background, bg.0.alpha()));
    }
    if let Some(image) = image {
        out.push((entity, Channel::Image, image.color.alpha()));
    }
    if let Some(text) = text {
        out.push((entity, Channel::Text, text.0.alpha()));
    }
    if let Some(border) = border {
        out.push((entity, Channel::Border, border.top.alpha()));
    }
}

fn write_alpha(entity: Entity, channel: Channel, alpha: f32, colors: &mut Query<Colors>) {
    let Ok((bg, image, text, border)) = colors.get_mut(entity) else {
        return;
    };
    match channel {
        Channel::Background => {
            if let Some(mut bg) = bg {
                bg.0.set_alpha(alpha);
            }
        }
        Channel::Image => {
            if let Some(mut image) = image {
                image.color.set_alpha(alpha);
            }
        }
        Channel::Text => {
            if let Some(mut text) = text {
                text.0.set_alpha(alpha);
            }
        }
        Channel::Border => {
            if let Some(mut border) = border {
                let c = border.top.with_alpha(alpha);
                border.set_all(c);
            }
        }
    }
}

/// Step every tween by the frame's time and apply it.
#[allow(clippy::type_complexity)]
pub fn run_tweens(
    mut commands: Commands,
    clock: super::clock::UiClock,
    mut nodes: Query<(
        Entity,
        &mut Tweens,
        Option<&mut UiTransform>,
        Option<&mut FadeBase>,
    )>,
    children: Query<&Children>,
    mut colors: Query<Colors>,
) {
    let dt = clock.dt();
    for (entity, mut tweens, transform, base) in &mut nodes {
        let mut transform_value = transform.as_deref().copied().unwrap_or_default();
        let mut moved = false;
        let mut opacity = None;
        for tween in tweens.list.iter_mut() {
            tween.advance(dt);
            let v = tween.value();
            match tween.prop {
                Prop::Opacity => opacity = Some(v),
                Prop::X => {
                    transform_value.translation.x = Val::Px(v);
                    moved = true;
                }
                Prop::Y => {
                    transform_value.translation.y = Val::Px(v);
                    moved = true;
                }
                Prop::Scale => {
                    transform_value.scale = Vec2::splat(v);
                    moved = true;
                }
            }
        }
        if moved {
            match transform {
                Some(mut t) => {
                    if *t != transform_value {
                        *t = transform_value;
                    }
                }
                None => {
                    commands.entity(entity).insert(transform_value);
                }
            }
        }
        if let Some(alpha) = opacity {
            match base {
                Some(base) => {
                    for (target, channel, own) in &base.0 {
                        write_alpha(*target, *channel, own * alpha, &mut colors);
                    }
                }
                None => {
                    let mut recorded = Vec::new();
                    read_alpha(entity, &mut colors, &mut recorded);
                    for child in children.iter_descendants(entity) {
                        read_alpha(child, &mut colors, &mut recorded);
                    }
                    for (target, channel, own) in &recorded {
                        write_alpha(*target, *channel, own * alpha, &mut colors);
                    }
                    commands.entity(entity).insert(FadeBase(recorded));
                }
            }
        }
        let before = tweens.list.len();
        tweens.list.retain(|t| !t.finished());
        if tweens.list.is_empty() && before > 0 {
            if tweens.despawn_when_done {
                commands.entity(entity).despawn();
            } else {
                commands.entity(entity).remove::<FadeBase>();
            }
        }
    }
}

pub fn run_count_ups(clock: super::clock::UiClock, mut counters: Query<(&mut CountUp, &mut Text)>) {
    let dt = clock.dt();
    for (mut counter, mut text) in &mut counters {
        if counter.elapsed < counter.duration {
            counter.elapsed = (counter.elapsed + dt).min(counter.duration);
        }
        let shown = (counter.format)(counter.value());
        if text.0 != shown {
            text.0 = shown;
        }
    }
}

/// Settle every one-shot tween and count-up at once (the UI gallery's still
/// captures).
#[cfg_attr(target_arch = "wasm32", allow(dead_code))]
pub fn settle_all(mut tweens: Query<&mut Tweens>, mut counters: Query<&mut CountUp>) {
    for mut t in &mut tweens {
        for tween in t.list.iter_mut() {
            tween.settle();
        }
    }
    for mut c in &mut counters {
        c.elapsed = c.duration;
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn eases_run_from_zero_to_one() {
        for ease in [Ease::Linear, Ease::OutCubic, Ease::InOutSine, Ease::OutBack] {
            assert!(ease.apply(0.0).abs() < 1e-5, "{ease:?}");
            assert!((ease.apply(1.0) - 1.0).abs() < 1e-5, "{ease:?}");
        }
        assert!(Ease::OutBack.apply(0.7) > 1.0);
    }

    #[test]
    fn a_tween_holds_through_its_delay_then_settles() {
        let mut t = Tween::slide_x(-40.0, 0.5).delay(0.25);
        t.advance(0.2);
        assert_eq!(t.value(), -40.0);
        t.advance(0.55);
        assert_eq!(t.value(), 0.0);
        assert!(t.finished());
    }

    #[test]
    fn a_ping_pong_tween_never_finishes() {
        let mut t = Tween::new(Prop::Scale, 1.0, 1.2, 0.5).ping_pong();
        t.advance(0.75);
        assert!(!t.finished());
        assert!((t.value() - 1.1).abs() < 0.06);
    }

    #[test]
    fn a_count_up_retargets_from_what_it_shows() {
        let mut c = CountUp::new(100.0, 1.0, |v| format!("{v:.0}"));
        c.elapsed = 1.0;
        c.retarget(40.0);
        assert_eq!(c.value(), 100.0);
        c.elapsed = 1.0;
        assert_eq!(c.value(), 40.0);
    }

    #[test]
    fn opacity_scales_the_subtree_and_the_tween_runs_on_time() {
        let mut app = App::new();
        app.init_resource::<Time<Real>>()
            .init_resource::<Time>()
            .add_systems(Update, run_tweens);
        let child = app
            .world_mut()
            .spawn((Node::default(), TextColor(Color::WHITE.with_alpha(0.5))))
            .id();
        let root = app
            .world_mut()
            .spawn((
                Node::default(),
                BackgroundColor(Color::BLACK),
                Tweens::new([Tween::new(Prop::Opacity, 0.5, 0.5, 1.0)]),
            ))
            .add_child(child)
            .id();
        app.update();
        let bg = app.world().get::<BackgroundColor>(root).unwrap().0.alpha();
        let text = app.world().get::<TextColor>(child).unwrap().0.alpha();
        assert!((bg - 0.5).abs() < 1e-5);
        assert!((text - 0.25).abs() < 1e-5);
    }
}
