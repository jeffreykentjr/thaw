//! Component constructors for the frosted glass HUD (art bible section 9):
//! glass panels with their frost, highlight, glow, corner frost, shadow and
//! ice brackets; buttons; hexagon command keys; 270 degree reserve gauges;
//! segmented bars and skewed cargo pips; plain meters; stat chips and
//! tooltips. Each reads its look from `tokens`, so callers name what they
//! show, never how it looks.

use crate::ui::interaction::{ControlButton, UiInteraction};
use bevy::ecs::system::SystemParam;
use bevy::prelude::*;
use bevy::text::LetterSpacing;
use bevy::window::PrimaryWindow;

use super::assets::{Face, Frame, UiArt, UiFonts, UiIcon};
use super::shapes::{MaterialNode, ShapeMaterial};
use super::tokens::{self, color, glass, motion, radius, size, space, tracking};

/// The HUD's art and fonts, for constructors.
#[derive(SystemParam)]
pub struct UiKit<'w> {
    pub art: Res<'w, UiArt>,
    pub fonts: Res<'w, UiFonts>,
}

/// The look of a glass panel.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Glass {
    Plain,
    /// Amber edge, fill and brackets: the alert strip.
    Alert,
    /// No brackets: tooltips, toasts and inner cards.
    Quiet,
}

impl UiKit<'_> {
    pub fn text(
        &self,
        value: impl Into<String>,
        face: Face,
        size: f32,
        color: Color,
    ) -> (Text, TextFont, TextColor) {
        self.fonts.text(value, face, size, color)
    }

    /// Tracked capitals: `spacing` is a multiple of the font size.
    pub fn caps(
        &self,
        value: impl Into<String>,
        face: Face,
        size: f32,
        color: Color,
        spacing: f32,
    ) -> ((Text, TextFont, TextColor), LetterSpacing) {
        (
            self.fonts
                .text(value.into().to_uppercase(), face, size, color),
            LetterSpacing::Rem(spacing),
        )
    }

    /// A panel caption: Condensed 13 px, .22em, capitals, dim.
    pub fn caption(
        &self,
        value: impl Into<String>,
    ) -> ((Text, TextFont, TextColor), LetterSpacing) {
        self.caps(
            value,
            Face::Caption,
            size::CAPTION,
            color::DIM,
            tracking::CAPTION,
        )
    }

    pub fn icon(&self, icon: UiIcon, px: f32, tint: Color) -> impl Bundle + use<> {
        (
            self.art.icon(icon, tint),
            Node {
                width: Val::Px(px),
                height: Val::Px(px),
                flex_shrink: 0.0,
                ..default()
            },
        )
    }

    /// A glass panel. Its padding defaults to `space::PAD`. The frost,
    /// highlight, glow, corner frost and brackets are children that
    /// `decorate_glass` puts first under the panel once it exists, so the
    /// caller's own children draw over them.
    pub fn glass(&self, kind: Glass, mut node: Node) -> impl Bundle + use<> {
        if node.padding == UiRect::ZERO {
            node.padding = UiRect::all(Val::Px(space::PAD));
        }
        node.border = UiRect::all(Val::Px(1.0));
        // A caller's own radius (the turn clock's capsule) is kept.
        let shaped = node.border_radius != BorderRadius::default();
        if !shaped {
            node.border_radius = BorderRadius::all(Val::Px(radius::PANEL));
        }
        let (fill, edge) = match kind {
            Glass::Alert => (glass::ALERT_FILL, color::AMBER.with_alpha(0.7)),
            _ => (glass::FILL, glass::EDGE),
        };
        (
            node,
            BackgroundColor(fill),
            BorderColor::all(edge),
            BoxShadow::new(
                glass::SHADOW,
                Val::Px(0.0),
                Val::Px(6.0),
                Val::Px(0.0),
                Val::Px(24.0),
            ),
            GlassDecor(kind),
        )
    }

    pub fn panel(&self, node: Node) -> impl Bundle + use<> {
        self.glass(Glass::Plain, node)
    }

    /// A small glass card without brackets (toasts, tooltips, inner rows).
    pub fn card(&self, node: Node) -> impl Bundle + use<> {
        self.glass(Glass::Quiet, node)
    }

    /// A hairline divider across its parent.
    pub fn hairline(&self) -> impl Bundle + use<> {
        (
            Node {
                width: Val::Percent(100.0),
                height: Val::Px(1.0),
                margin: UiRect::vertical(Val::Px(space::SM)),
                flex_shrink: 0.0,
                ..default()
            },
            BackgroundColor(glass::HAIR),
        )
    }
}

/// A glass panel's own decoration (frost, glow, highlight, brackets), as
/// against what the panel holds.
#[derive(Component)]
pub struct GlassTrim;

/// A glass panel waiting for its decoration.
#[derive(Component, Clone, Copy)]
pub struct GlassDecor(pub Glass);

/// Give each new glass panel its decoration, as its first children: the
/// tiled frost, corner frost (not on a shaped panel), the top glow and
/// highlight inside the top corners' curve, and the two ice (or amber)
/// brackets 2 px outside the edge.
pub fn decorate_glass(
    mut commands: Commands,
    art: Res<UiArt>,
    panels: Query<(Entity, &GlassDecor, &Node), Added<GlassDecor>>,
) {
    for (entity, decor, node) in &panels {
        let kind = decor.0;
        let px = |v: CornerRadius| match if v.x == Val::Auto { v.y } else { v.x } {
            Val::Px(p) => p,
            _ => 0.0,
        };
        // Corner frost reads on large panels; a shaped capsule, a small
        // quiet card (a toast, a tooltip, the command hint) and the short
        // alert strip, which the frost would light end to end, go without.
        let shaped = px(node.border_radius.top_left) > radius::PANEL + 0.5
            || matches!(kind, Glass::Quiet | Glass::Alert);
        let inset_l = px(node.border_radius.top_left).max(radius::PANEL);
        let inset_r = px(node.border_radius.top_right).max(radius::PANEL);
        let bracket = if kind == Glass::Alert {
            color::AMBER
        } else {
            color::ICE
        };
        // Corner frost stays in the corners, out of the text rows (art
        // bible 9): about the panel's padding and a half.
        let frost_r = 34.0;
        let fill_all = || Node {
            position_type: PositionType::Absolute,
            left: Val::Px(0.0),
            right: Val::Px(0.0),
            top: Val::Px(0.0),
            bottom: Val::Px(0.0),
            ..default()
        };
        let frost_corner = |at: UiPosition, tint: Color, r: f32| {
            BackgroundGradient::from(RadialGradient::new(
                at,
                RadialGradientShape::Circle(Val::Px(r)),
                vec![
                    ColorStop::new(tint, Val::Px(0.0)),
                    ColorStop::new(tint.with_alpha(0.0), Val::Px(r)),
                ],
            ))
        };
        let corner = |left: bool| {
            let b = glass::BRACKET_STROKE;
            let off = Val::Px(-(b + 1.0));
            (
                Node {
                    position_type: PositionType::Absolute,
                    width: Val::Px(glass::BRACKET),
                    height: Val::Px(glass::BRACKET),
                    left: if left { off } else { Val::Auto },
                    top: if left { off } else { Val::Auto },
                    right: if left { Val::Auto } else { off },
                    bottom: if left { Val::Auto } else { off },
                    border: if left {
                        UiRect::new(Val::Px(b), Val::ZERO, Val::Px(b), Val::ZERO)
                    } else {
                        UiRect::new(Val::ZERO, Val::Px(b), Val::ZERO, Val::Px(b))
                    },
                    ..default()
                },
                BorderColor::all(bracket.with_alpha(0.9)),
            )
        };
        let mut ids = Vec::new();
        ids.push(
            commands
                .spawn((
                    fill_all(),
                    ImageNode {
                        image: art.frost.clone(),
                        color: glass::FROST_TINT,
                        image_mode: NodeImageMode::Tiled {
                            tile_x: true,
                            tile_y: true,
                            stretch_value: 1.0,
                        },
                        ..default()
                    },
                ))
                .id(),
        );
        if !shaped {
            ids.push(
                commands
                    .spawn((
                        fill_all(),
                        frost_corner(UiPosition::TOP_LEFT, glass::FROST_TL, frost_r),
                    ))
                    .id(),
            );
            ids.push(
                commands
                    .spawn((
                        fill_all(),
                        frost_corner(UiPosition::BOTTOM_RIGHT, glass::FROST_BR, frost_r),
                    ))
                    .id(),
            );
        }
        // A short chip (the MENU key) gets no glow: it would fill it.
        let short = matches!(node.height, Val::Px(h) if h < 48.0);
        if !short {
            ids.push(
                commands
                    .spawn((
                        // Full width with the panel's own top corners, so it
                        // follows a capsule's curve rather than a straight strip.
                        Node {
                            position_type: PositionType::Absolute,
                            left: Val::Px(0.0),
                            right: Val::Px(0.0),
                            top: Val::Px(0.0),
                            height: Val::Px(16.0),
                            border_radius: BorderRadius {
                                top_left: node.border_radius.top_left,
                                top_right: node.border_radius.top_right,
                                ..default()
                            },
                            ..default()
                        },
                        BackgroundGradient::from(LinearGradient::to_bottom(vec![
                            ColorStop::new(glass::GLOW, Val::Px(0.0)),
                            ColorStop::new(glass::GLOW.with_alpha(0.0), Val::Px(12.0)),
                        ])),
                    ))
                    .id(),
            );
        }
        ids.push(
            commands
                .spawn((
                    Node {
                        position_type: PositionType::Absolute,
                        left: Val::Px(inset_l),
                        right: Val::Px(inset_r),
                        top: Val::Px(0.0),
                        height: Val::Px(1.0),
                        ..default()
                    },
                    BackgroundColor(glass::HIGHLIGHT),
                ))
                .id(),
        );
        if kind != Glass::Quiet {
            ids.push(commands.spawn(corner(true)).id());
            ids.push(commands.spawn(corner(false)).id());
        }
        for id in &ids {
            commands.entity(*id).insert(GlassTrim);
        }
        commands.entity(entity).insert_children(0, &ids);
    }
}

/// A clickable button. `disabled` blocks the press look and clicks; `active`
/// shows it selected (a toggled layer, the armed command).
#[derive(Component, Default, Clone, Copy, PartialEq, Eq, Debug)]
pub struct UiButton {
    pub disabled: bool,
    pub active: bool,
}

/// A hotkey mark on a button or key.
#[derive(Component)]
pub struct HotkeyBadge;

/// A command key: a hexagon (`ShapeMaterial`), a 28 px icon, a Condensed
/// label under it and the hotkey in mono at the top right. `extra` goes on
/// the key (its action marker).
#[derive(Component)]
pub struct HexKey {
    pub icon: Entity,
    pub label: Entity,
    pub hex: Entity,
}

/// What a key shows in its hexagon: an icon, or a short glyph ("+").
#[derive(Clone, Copy, Debug)]
pub enum KeyGlyph<'a> {
    Icon(UiIcon),
    Text(&'a str),
}

/// Spawn a hexagon key; returns the key and its glyph (icon or text).
pub fn hex_key(
    p: &mut ChildSpawnerCommands,
    kit: &UiKit,
    shapes: &mut Assets<ShapeMaterial>,
    glyph: KeyGlyph,
    label: &str,
    hotkey: Option<&str>,
    extra: impl Bundle,
) -> (Entity, Entity) {
    let mut key = p.spawn((
        ControlButton,
        UiButton::default(),
        Node {
            width: Val::Px(78.0),
            height: Val::Px(86.0),
            flex_direction: FlexDirection::Column,
            align_items: AlignItems::Center,
            flex_shrink: 0.0,
            ..default()
        },
        extra,
    ));
    let key_id = key.id();
    let mut parts = (
        Entity::PLACEHOLDER,
        Entity::PLACEHOLDER,
        Entity::PLACEHOLDER,
    );
    key.with_children(|k| {
        parts.2 = k
            .spawn((
                MaterialNode(shapes.add(ShapeMaterial::hex(false))),
                Node {
                    position_type: PositionType::Absolute,
                    left: Val::Px(-2.0),
                    right: Val::Px(-2.0),
                    top: Val::Px(-6.0),
                    height: Val::Px(82.0),
                    ..default()
                },
            ))
            .id();
        let slot = Node {
            width: Val::Px(28.0),
            height: Val::Px(28.0),
            margin: UiRect::top(Val::Px(20.0)),
            justify_content: JustifyContent::Center,
            align_items: AlignItems::Center,
            ..default()
        };
        parts.0 = match glyph {
            KeyGlyph::Icon(icon) => k.spawn((kit.art.icon(icon, color::INK), slot)).id(),
            KeyGlyph::Text(t) => k
                .spawn((kit.text(t, Face::Display, 30.0, color::INK), slot))
                .id(),
        };
        parts.1 = k
            .spawn((
                kit.caps(label, Face::Caption, 13.0, color::DIM, tracking::MARKER),
                TextLayout::default().with_linebreak(LineBreak::NoWrap),
                Node {
                    position_type: PositionType::Absolute,
                    bottom: Val::Px(0.0),
                    ..default()
                },
            ))
            .id();
        if let Some(h) = hotkey {
            k.spawn((
                HotkeyBadge,
                kit.text(h, Face::Mono, 10.5, color::DIM),
                Node {
                    position_type: PositionType::Absolute,
                    top: Val::Px(0.0),
                    right: Val::Px(8.0),
                    ..default()
                },
            ));
        }
    });
    p.commands().entity(key_id).insert(HexKey {
        icon: parts.0,
        label: parts.1,
        hex: parts.2,
    });
    (key_id, parts.0)
}

/// Keep each hexagon key's rim, icon and label in step with its button
/// state: an armed or hovered key lights in ice; a disabled one dims.
#[allow(clippy::type_complexity)]
pub fn hex_key_visuals(
    keys: Query<
        (&HexKey, &UiInteraction, &UiButton),
        Or<(Changed<UiInteraction>, Changed<UiButton>, Added<HexKey>)>,
    >,
    mut images: Query<&mut ImageNode>,
    mut labels: Query<&mut TextColor>,
    nodes: Query<&MaterialNode<ShapeMaterial>>,
    mut shapes: ResMut<Assets<ShapeMaterial>>,
) {
    for (key, interaction, button) in &keys {
        let look = button_look(*interaction, *button);
        let selected = matches!(look, ButtonLook::Hover | ButtonLook::Pressed);
        // Enabled keys read in ink with a rim; a disabled key is dim at 45%
        // with no rim; only the selected key lights in ice.
        let tint = match look {
            ButtonLook::Disabled => color::DIM.with_alpha(0.6),
            _ if selected => color::ICE,
            _ => color::INK,
        };
        if let Ok(mut image) = images.get_mut(key.icon)
            && image.color != tint
        {
            image.color = tint;
        }
        if let Ok(mut label) = labels.get_mut(key.label) {
            label.0 = tint;
        }
        if let Ok(node) = nodes.get(key.hex)
            && let Some(mut m) = shapes.get_mut(&node.0)
        {
            light_key(&mut m, *interaction, *button);
        }
    }
}

/// An open turn already lights Move. Only a pointer on the key lifts
/// the color of its face, so the two states remain distinct.
fn light_key(m: &mut ShapeMaterial, interaction: UiInteraction, button: UiButton) {
    let pointed = !button.disabled && interaction != UiInteraction::None;
    m.set_selected(!button.disabled && (button.active || pointed));
    m.set_hovered(pointed);
    m.set_rim(if button.disabled { 0.20 } else { 0.55 });
}

/// Spawn a menu button: a label, optionally a hotkey on the right.
pub fn text_button(
    p: &mut ChildSpawnerCommands,
    kit: &UiKit,
    label: &str,
    hotkey: Option<&str>,
    extra: impl Bundle,
) -> Entity {
    let mut button = p.spawn((
        ControlButton,
        UiButton::default(),
        Node {
            min_width: Val::Px(220.0),
            height: Val::Px(42.0),
            padding: UiRect::horizontal(Val::Px(space::LG)),
            justify_content: JustifyContent::SpaceBetween,
            align_items: AlignItems::Center,
            column_gap: Val::Px(space::MD),
            border: UiRect::all(Val::Px(1.0)),
            border_radius: BorderRadius::all(Val::Px(radius::PANEL)),
            ..default()
        },
        BackgroundColor(BUTTON_FILL),
        BorderColor::all(glass::EDGE),
        extra,
    ));
    button.with_children(|b| {
        b.spawn(kit.caps(
            label,
            Face::Caption,
            size::BODY + 1.0,
            color::INK,
            tracking::MARKER,
        ));
        if let Some(key) = hotkey {
            b.spawn((
                HotkeyBadge,
                kit.text(key, Face::Mono, size::MONO_SMALL, color::DIM),
            ));
        }
    });
    button.id()
}

/// Buttons use the panel glass fill, so their text keeps the contrast
/// floor over lit snow.
const BUTTON_FILL: Color = glass::FILL;

/// The four looks of a button.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum ButtonLook {
    Idle,
    Hover,
    Pressed,
    Disabled,
}

pub fn button_look(interaction: UiInteraction, button: UiButton) -> ButtonLook {
    if button.disabled {
        ButtonLook::Disabled
    } else {
        match interaction {
            UiInteraction::Pressed => ButtonLook::Pressed,
            UiInteraction::Hovered => ButtonLook::Hover,
            UiInteraction::None if button.active => ButtonLook::Hover,
            UiInteraction::None => ButtonLook::Idle,
        }
    }
}

/// Plain buttons: fill and edge by state, a 90 ms press, and the interface
/// sounds. Hexagon keys take their look from `hex_key_visuals`.
#[allow(clippy::type_complexity)]
pub fn button_visuals(
    mut sound: MessageWriter<crate::audio::UiSound>,
    mut buttons: Query<
        (
            Ref<UiInteraction>,
            &UiButton,
            Option<&mut BackgroundColor>,
            Option<&mut BorderColor>,
            Option<&mut UiTransform>,
            Has<HexKey>,
        ),
        Or<(Changed<UiInteraction>, Changed<UiButton>, Added<UiButton>)>,
    >,
) {
    for (interaction, button, bg, border, transform, hex) in &mut buttons {
        let look = button_look(*interaction, *button);
        if interaction.is_changed() {
            match (*interaction, button.disabled) {
                (UiInteraction::Pressed, false) => {
                    sound.write(crate::audio::UiSound::Click);
                }
                (UiInteraction::Pressed, true) => {
                    sound.write(crate::audio::UiSound::Error);
                }
                (UiInteraction::Hovered, false) => {
                    sound.write(crate::audio::UiSound::Hover);
                }
                _ => {}
            }
        }
        if let Some(mut t) = transform {
            t.scale = Vec2::splat(if look == ButtonLook::Pressed {
                0.96
            } else {
                1.0
            });
        }
        if hex {
            continue;
        }
        let (fill, edge) = match look {
            ButtonLook::Idle => (BUTTON_FILL, glass::EDGE),
            ButtonLook::Hover => (BUTTON_FILL, color::ICE.with_alpha(0.85)),
            ButtonLook::Pressed => (
                Color::srgba(0.12, 0.2, 0.26, 0.85),
                color::ICE.with_alpha(0.95),
            ),
            ButtonLook::Disabled => (BUTTON_FILL.with_alpha(0.4), glass::HAIR),
        };
        if let Some(mut bg) = bg
            && bg.0 != fill
        {
            bg.0 = fill;
        }
        if let Some(mut border) = border {
            let want = BorderColor::all(edge);
            if *border != want {
                *border = want;
            }
        }
    }
}

/// A plain meter: an icon, a 5 px bar with an eased fill, and a mono
/// value. Set `target` (0 to 1) and `label`; it turns amber at or under
/// `low`.
#[derive(Component, Clone, Debug)]
pub struct Meter {
    pub target: f32,
    pub shown: f32,
    pub label: String,
    pub color: Color,
    pub low: f32,
}

impl Meter {
    pub fn new(color: Color) -> Self {
        Meter {
            target: 0.0,
            shown: 0.0,
            label: String::new(),
            color,
            low: tokens::LOW_FRACTION,
        }
    }

    pub fn is_low(&self) -> bool {
        self.target <= self.low
    }
}

#[derive(Component)]
pub struct MeterFill;

#[derive(Component)]
pub struct MeterValue;

#[derive(Component)]
pub struct MeterIcon;

/// Spawn a plain meter; `extra` goes on its root with the `Meter`.
pub fn icon_meter(
    p: &mut ChildSpawnerCommands,
    kit: &UiKit,
    icon: UiIcon,
    tint: Color,
    extra: impl Bundle,
) -> Entity {
    p.spawn((
        Meter::new(tint),
        Node {
            width: Val::Percent(100.0),
            flex_direction: FlexDirection::Row,
            align_items: AlignItems::Center,
            column_gap: Val::Px(space::SM + 2.0),
            ..default()
        },
        extra,
    ))
    .with_children(|row| {
        row.spawn((MeterIcon, kit.icon(icon, 16.0, tint)));
        row.spawn((
            Node {
                flex_grow: 1.0,
                height: Val::Px(5.0),
                ..default()
            },
            BackgroundColor(color::TRACK),
        ))
        .with_child((
            MeterFill,
            Node {
                width: Val::Percent(0.0),
                height: Val::Percent(100.0),
                ..default()
            },
            BackgroundColor(tint),
        ));
        row.spawn((
            MeterValue,
            kit.text("", Face::MonoBold, size::LABEL, color::INK),
            Node {
                min_width: Val::Px(48.0),
                justify_content: JustifyContent::End,
                ..default()
            },
            TextLayout::justify(Justify::End),
        ));
    })
    .id()
}

/// The amber pulse: 0 to 1 and back over `motion::PULSE`, on real time.
pub fn pulse(elapsed: f32) -> f32 {
    let phase = (elapsed / motion::PULSE).fract();
    0.5 - 0.5 * (phase * std::f32::consts::TAU).cos()
}

/// A value's easing step toward its target over about `motion::VALUE`.
pub fn ease_toward(shown: f32, target: f32, dt: f32) -> f32 {
    let k = 1.0 - (-dt * 4.0 / motion::VALUE).exp();
    let next = shown + (target - shown) * k;
    if (next - target).abs() < 1e-3 {
        target
    } else {
        next
    }
}

#[allow(clippy::type_complexity)]
pub fn run_meters(
    clock: super::clock::UiClock,
    mut meters: Query<(&mut Meter, &Children)>,
    children: Query<&Children>,
    mut fills: Query<(&mut Node, &mut BackgroundColor), With<MeterFill>>,
    mut values: Query<(&mut Text, &mut TextColor), With<MeterValue>>,
    mut icons: Query<&mut ImageNode, With<MeterIcon>>,
) {
    let dt = clock.dt();
    let glow = pulse(clock.elapsed());
    for (mut meter, kids) in &mut meters {
        let target = meter.target.clamp(0.0, 1.0);
        let shown = ease_toward(meter.shown, target, dt);
        if meter.shown != shown {
            meter.shown = shown;
        }
        let low = meter.is_low();
        let tint = if low {
            color::AMBER.mix(&Color::WHITE, 0.3 * glow)
        } else {
            meter.color
        };
        for child in kids.iter() {
            for node in std::iter::once(child).chain(children.iter_descendants(child)) {
                if let Ok((mut n, mut bg)) = fills.get_mut(node) {
                    let w = Val::Percent(meter.shown * 100.0);
                    if n.width != w {
                        n.width = w;
                    }
                    if bg.0 != tint {
                        bg.0 = tint;
                    }
                }
                if let Ok((mut text, mut c)) = values.get_mut(node) {
                    if text.0 != meter.label {
                        text.0.clone_from(&meter.label);
                    }
                    let want = if low { color::AMBER } else { color::INK };
                    if c.0 != want {
                        c.0 = want;
                    }
                }
                if let Ok(mut image) = icons.get_mut(node)
                    && image.color != meter.color
                {
                    image.color = meter.color;
                }
            }
        }
    }
}

/// A reserve gauge: a 270 degree arc (88 px), the value in mono at its
/// center, the icon under the value, the label under the arc. Low values
/// turn the value, label and track amber.
#[derive(Component, Clone, Debug)]
pub struct Gauge {
    pub target: f32,
    pub shown: f32,
    pub color: Color,
    pub arc: Entity,
    pub value: Entity,
    pub label: Entity,
}

pub fn gauge(
    p: &mut ChildSpawnerCommands,
    kit: &UiKit,
    shapes: &mut Assets<ShapeMaterial>,
    icon: UiIcon,
    tint: Color,
    label: &str,
    extra: impl Bundle,
) -> Entity {
    let mut root = p.spawn((
        Node {
            width: Val::Px(88.0),
            flex_direction: FlexDirection::Column,
            align_items: AlignItems::Center,
            ..default()
        },
        extra,
    ));
    let id = root.id();
    let mut parts = (
        Entity::PLACEHOLDER,
        Entity::PLACEHOLDER,
        Entity::PLACEHOLDER,
    );
    root.with_children(|g| {
        g.spawn(Node {
            width: Val::Px(88.0),
            height: Val::Px(88.0),
            flex_direction: FlexDirection::Column,
            align_items: AlignItems::Center,
            ..default()
        })
        .with_children(|dial| {
            parts.0 = dial
                .spawn((
                    MaterialNode(shapes.add(ShapeMaterial::gauge(0.0, tint))),
                    Node {
                        position_type: PositionType::Absolute,
                        width: Val::Px(88.0),
                        height: Val::Px(88.0),
                        ..default()
                    },
                ))
                .id();
            parts.1 = dial
                .spawn((
                    kit.text("", Face::MonoBold, size::GAUGE, color::INK),
                    Node {
                        margin: UiRect::top(Val::Px(29.0)),
                        ..default()
                    },
                ))
                .id();
            dial.spawn(kit.icon(icon, 16.0, tint));
        });
        parts.2 = g
            .spawn((
                kit.caps(
                    label,
                    Face::Caption,
                    size::GAUGE_LABEL,
                    tint,
                    tracking::GAUGE,
                ),
                Node {
                    margin: UiRect::top(Val::Px(-6.0)),
                    ..default()
                },
            ))
            .id();
    });
    p.commands().entity(id).insert(Gauge {
        target: 0.0,
        shown: 0.0,
        color: tint,
        arc: parts.0,
        value: parts.1,
        label: parts.2,
    });
    id
}

pub fn run_gauges(
    clock: super::clock::UiClock,
    mut gauges: Query<&mut Gauge>,
    nodes: Query<&MaterialNode<ShapeMaterial>>,
    mut shapes: ResMut<Assets<ShapeMaterial>>,
    mut texts: Query<(&mut Text, &mut TextColor)>,
) {
    let dt = clock.dt();
    let glow = pulse(clock.elapsed());
    for mut g in &mut gauges {
        let target = g.target.clamp(0.0, 1.0);
        let shown = ease_toward(g.shown, target, dt);
        if g.shown != shown {
            g.shown = shown;
        }
        let low = target <= tokens::LOW_FRACTION;
        if let Ok(node) = nodes.get(g.arc)
            && let Some(mut m) = shapes.get_mut(&node.0)
        {
            let fresh = ShapeMaterial::gauge(g.shown, g.color);
            if m.u != fresh.u {
                *m = fresh;
            }
        }
        let value = format!("{:.0}%", target * 100.0);
        let amber = color::AMBER.mix(&Color::WHITE, 0.25 * glow);
        if let Ok((mut t, mut c)) = texts.get_mut(g.value) {
            if t.0 != value {
                t.0 = value;
            }
            let want = if low { amber } else { color::INK };
            if c.0 != want {
                c.0 = want;
            }
        }
        if let Ok((_, mut c)) = texts.get_mut(g.label) {
            let want = if low { amber } else { g.color };
            if c.0 != want {
                c.0 = want;
            }
        }
    }
}

/// A segmented bar (energy): `count` segments, lit up to `target`.
#[derive(Component, Clone, Debug)]
pub struct Segments {
    pub target: f32,
    pub color: Color,
}

#[derive(Component)]
pub struct Segment(pub usize, pub usize);

pub fn segments(
    p: &mut ChildSpawnerCommands,
    count: usize,
    tint: Color,
    extra: impl Bundle,
) -> Entity {
    p.spawn((
        Segments {
            target: 0.0,
            color: tint,
        },
        Node {
            flex_grow: 1.0,
            column_gap: Val::Px(2.0),
            ..default()
        },
        extra,
    ))
    .with_children(|s| {
        for i in 0..count {
            s.spawn((
                Segment(i, count),
                Node {
                    flex_grow: 1.0,
                    height: Val::Px(7.0),
                    ..default()
                },
                BackgroundColor(color::TRACK),
                BoxShadow::default(),
            ));
        }
    })
    .id()
}

pub fn run_segments(
    bars: Query<(&Segments, &Children), Changed<Segments>>,
    mut segs: Query<(&Segment, &mut BackgroundColor, &mut BoxShadow)>,
) {
    for (bar, kids) in &bars {
        for child in kids.iter() {
            if let Ok((seg, mut bg, mut shadow)) = segs.get_mut(child) {
                let lit = (seg.0 as f32 + 0.5) / seg.1 as f32 <= bar.target.clamp(0.0, 1.0);
                bg.0 = if lit { bar.color } else { color::TRACK };
                *shadow = if lit {
                    BoxShadow::new(
                        bar.color.with_alpha(0.6),
                        Val::ZERO,
                        Val::ZERO,
                        Val::ZERO,
                        Val::Px(6.0),
                    )
                } else {
                    BoxShadow::default()
                };
            }
        }
    }
}

/// Skewed cargo pips: one per unit of capacity, filled for each item.
#[derive(Component, Clone, Debug, Default)]
pub struct Pips {
    pub filled: usize,
    pub capacity: usize,
}

#[derive(Component)]
pub struct Pip(pub usize);

pub const MAX_PIPS: usize = 8;

pub fn pips(p: &mut ChildSpawnerCommands, kit: &UiKit, extra: impl Bundle) -> Entity {
    p.spawn((
        Pips::default(),
        Node {
            column_gap: Val::Px(4.0),
            align_items: AlignItems::Center,
            ..default()
        },
        extra,
    ))
    .with_children(|r| {
        for i in 0..MAX_PIPS {
            r.spawn((
                Pip(i),
                kit.art.shape(Frame::PipOff, color::ICE),
                Node {
                    width: Val::Px(20.0),
                    height: Val::Px(10.0),
                    display: Display::None,
                    ..default()
                },
            ));
        }
    })
    .id()
}

pub fn run_pips(
    art: Res<UiArt>,
    bars: Query<(&Pips, &Children), Changed<Pips>>,
    mut pips: Query<(&Pip, &mut ImageNode, &mut Node)>,
) {
    for (bar, kids) in &bars {
        for child in kids.iter() {
            if let Ok((pip, mut image, mut node)) = pips.get_mut(child) {
                node.display = if pip.0 < bar.capacity {
                    Display::Flex
                } else {
                    Display::None
                };
                let want = art.frame(if pip.0 < bar.filled {
                    Frame::PipOn
                } else {
                    Frame::PipOff
                });
                if image.image != want {
                    image.image = want;
                }
            }
        }
    }
}

/// A stat chip: an icon and a short mono value.
pub fn stat_chip(
    p: &mut ChildSpawnerCommands,
    kit: &UiKit,
    icon: UiIcon,
    tint: Color,
    value: &str,
    text_marker: impl Bundle,
) -> Entity {
    p.spawn(Node {
        flex_direction: FlexDirection::Row,
        align_items: AlignItems::Center,
        column_gap: Val::Px(space::XS + 2.0),
        ..default()
    })
    .with_children(|c| {
        c.spawn(kit.icon(icon, 16.0, tint));
        c.spawn((
            kit.text(value, Face::MonoBold, size::BODY, color::INK),
            text_marker,
        ));
    })
    .id()
}

/// Hover help: a title and a body shown in the shared tooltip card after a
/// short hover. Put it on a node with `UiInteraction` (a `ControlButton` has one).
#[derive(Component, Clone, Debug, Default)]
pub struct Tooltip {
    pub title: String,
    pub body: String,
}

impl Tooltip {
    pub fn new(title: impl Into<String>, body: impl Into<String>) -> Self {
        Tooltip {
            title: title.into(),
            body: body.into(),
        }
    }
}

/// Descendant controls place upward-opening tooltips above this panel.
#[derive(Component)]
pub struct TooltipAnchor;

#[derive(Component)]
pub struct TooltipCard;

#[derive(Component)]
pub enum TooltipText {
    Title,
    Body,
}

/// Seconds of hover before a tooltip shows.
const TOOLTIP_DELAY: f32 = 0.35;

pub fn spawn_tooltip(mut commands: Commands, kit: UiKit) {
    commands
        .spawn((
            TooltipCard,
            GlobalZIndex(60),
            Visibility::Hidden,
            kit.card(Node {
                position_type: PositionType::Absolute,
                width: Val::Px(300.0),
                max_width: Val::Px(300.0),
                flex_direction: FlexDirection::Column,
                row_gap: Val::Px(space::XS),
                padding: UiRect::axes(Val::Px(space::MD), Val::Px(space::SM + 2.0)),
                ..default()
            }),
        ))
        .with_children(|c| {
            c.spawn((
                TooltipText::Title,
                kit.text("", Face::Display, size::NAME, color::INK),
                Node {
                    width: Val::Percent(100.0),
                    flex_shrink: 0.0,
                    ..default()
                },
            ));
            c.spawn((
                TooltipText::Body,
                kit.text("", Face::Body, size::BODY, color::DIM),
                Node {
                    width: Val::Percent(100.0),
                    flex_shrink: 0.0,
                    ..default()
                },
            ));
        });
}

#[allow(clippy::type_complexity, clippy::too_many_arguments)]
pub fn run_tooltip(
    clock: super::clock::UiClock,
    window: Single<&Window, With<PrimaryWindow>>,
    scale: Res<UiScale>,
    sources: Query<(
        Entity,
        &UiInteraction,
        &Tooltip,
        &ComputedNode,
        &UiGlobalTransform,
    )>,
    anchors: Query<(
        &ComputedNode,
        &UiGlobalTransform,
        Option<&ChildOf>,
        Option<&TooltipAnchor>,
    )>,
    desk: Option<Res<crate::seat::controls::SeatDesk>>,
    mut card: Query<(&mut Node, &mut Visibility), With<TooltipCard>>,
    mut texts: Query<(&TooltipText, &mut Text)>,
    mut hover: Local<Option<(Entity, f32)>>,
) {
    // The keys belong to the radio form while it is open, and a tooltip from
    // the pointer left behind would cover it.
    let writing = desk.is_some_and(|d| d.mode == crate::seat::desk::Mode::Compose);
    let hovered = sources.iter().find(|(_, i, tip, _, _)| {
        !writing
            && !tip.title.is_empty()
            && matches!(i, UiInteraction::Hovered | UiInteraction::Pressed)
    });
    let Ok((mut node, mut vis)) = card.single_mut() else {
        return;
    };
    let Some((entity, _, tip, source, at)) = hovered else {
        *hover = None;
        if *vis != Visibility::Hidden {
            *vis = Visibility::Hidden;
        }
        return;
    };
    let since = match *hover {
        Some((e, t)) if e == entity => t,
        _ => {
            *hover = Some((entity, clock.elapsed()));
            clock.elapsed()
        }
    };
    let show = !clock.still() && clock.elapsed() - since >= TOOLTIP_DELAY;
    let want = if show {
        Visibility::Inherited
    } else {
        Visibility::Hidden
    };
    if *vis != want {
        *vis = want;
    }
    for (which, mut text) in &mut texts {
        let value = match which {
            TooltipText::Title => &tip.title,
            TooltipText::Body => &tip.body,
        };
        if &text.0 != value {
            text.0.clone_from(value);
        }
    }
    if let Some(cursor) = window.cursor_position() {
        // UI nodes are placed in logical UI pixels: divide by the scale.
        let s = scale.0.max(0.1);
        let (w, h, c) = (window.width() / s, window.height() / s, cursor / s);
        // Keep the card on screen: flip left or up near the right or bottom.
        let right = c.x > w - 320.0;
        let below = c.y < h - 140.0;
        node.left = if right {
            Val::Auto
        } else {
            Val::Px(c.x + 18.0)
        };
        node.right = if right {
            Val::Px(w - c.x + 12.0)
        } else {
            Val::Auto
        };
        node.top = if below {
            Val::Px(c.y + 20.0)
        } else {
            Val::Auto
        };
        node.bottom = if below {
            Val::Auto
        } else {
            let mut top = at.translation.y - source.size().y / 2.0;
            let mut ancestor = entity;
            while let Ok((bounds, position, parent, anchor)) = anchors.get(ancestor) {
                if anchor.is_some() {
                    top = position.translation.y - bounds.size().y / 2.0;
                    break;
                }
                let Some(parent) = parent else { break };
                ancestor = parent.parent();
            }
            Val::Px(h - top / window.scale_factor().max(0.1) / s + 16.0)
        };
    }
}

/// `UiScale` follows the window height: height / 1080, clamped to
/// [.83, 1], so body text never renders below 12 px.
pub fn fit_ui_scale(window: Single<&Window, With<PrimaryWindow>>, mut scale: ResMut<UiScale>) {
    let s = ui_scale_for(window.height());
    if (scale.0 - s).abs() > 1e-4 {
        scale.0 = s;
    }
}

pub fn ui_scale_for(height: f32) -> f32 {
    (height / 1080.0).clamp(tokens::UI_SCALE_MIN, tokens::UI_SCALE_MAX)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn button_looks_follow_state() {
        let idle = UiButton::default();
        assert_eq!(button_look(UiInteraction::None, idle), ButtonLook::Idle);
        assert_eq!(button_look(UiInteraction::Hovered, idle), ButtonLook::Hover);
        assert_eq!(
            button_look(UiInteraction::Pressed, idle),
            ButtonLook::Pressed
        );
        let off = UiButton {
            disabled: true,
            active: true,
        };
        assert_eq!(
            button_look(UiInteraction::Pressed, off),
            ButtonLook::Disabled
        );
        let on = UiButton {
            disabled: false,
            active: true,
        };
        assert_eq!(button_look(UiInteraction::None, on), ButtonLook::Hover);
    }

    #[test]
    fn a_hover_changes_even_an_armed_key_and_clears_when_the_pointer_leaves() {
        let armed = UiButton {
            active: true,
            disabled: false,
        };
        let mut key = ShapeMaterial::hex(false);
        light_key(&mut key, UiInteraction::None, armed);
        let resting = key.u;
        light_key(&mut key, UiInteraction::Hovered, armed);
        assert_ne!(key.u.fill, resting.fill);
        light_key(&mut key, UiInteraction::None, armed);
        assert_eq!(key.u, resting);
        light_key(
            &mut key,
            UiInteraction::Hovered,
            UiButton {
                disabled: true,
                ..armed
            },
        );
        assert_eq!(key.u.fill, resting.fill);
    }

    #[test]
    fn no_tooltip_covers_the_radio_form() {
        use crate::seat::controls::SeatDesk;
        let mut app = App::new();
        app.init_resource::<Time<Real>>()
            .init_resource::<Time>()
            .init_resource::<UiScale>()
            .init_resource::<SeatDesk>()
            .add_systems(Update, run_tooltip);
        app.world_mut().spawn((Window::default(), PrimaryWindow));
        app.world_mut().spawn((
            UiInteraction::Hovered,
            Tooltip::new("Biologist", "Reports through the radio."),
            ComputedNode::default(),
            UiGlobalTransform::default(),
        ));
        let card = (TooltipCard, Node::default(), Visibility::Hidden);
        let card = app.world_mut().spawn(card).id();
        app.update();
        app.world_mut()
            .resource_mut::<Time<Real>>()
            .advance_by(std::time::Duration::from_secs(1));
        app.update();
        let shown = |app: &App| *app.world().get::<Visibility>(card).unwrap();
        assert_eq!(shown(&app), Visibility::Inherited);
        app.world_mut().resource_mut::<SeatDesk>().mode = crate::seat::desk::Mode::Compose;
        app.update();
        assert_eq!(shown(&app), Visibility::Hidden);
    }

    #[test]
    fn values_ease_and_arrive() {
        let mut shown = 0.0;
        for _ in 0..120 {
            shown = ease_toward(shown, 0.8, 1.0 / 60.0);
        }
        assert_eq!(shown, 0.8);
        let early = ease_toward(0.0, 1.0, motion::VALUE / 4.0);
        assert!(early > 0.5 && early < 0.8, "{early}");
    }

    #[test]
    fn the_pulse_stays_in_range() {
        for i in 0..50 {
            let v = pulse(i as f32 * 0.07);
            assert!((0.0..=1.0).contains(&v));
        }
        assert!(pulse(0.0) < 0.01);
    }

    #[test]
    fn body_text_never_renders_under_12_px() {
        for h in [600.0, 740.0, 900.0, 1080.0, 1440.0] {
            let s = ui_scale_for(h);
            assert!(size::BODY * s >= 12.0, "{h}: {}", size::BODY * s);
            assert!(s <= 1.0);
        }
    }
}
