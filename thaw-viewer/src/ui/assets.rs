//! The HUD's bundled art: one font resource for every player view, the
//! icon grid and the 9-slice frames. Everything is compiled in, as the
//! rest of the viewer's art is, so native and browser builds lay out with
//! the same metrics and need no asset request.

use bevy::asset::RenderAssetUsages;
use bevy::image::{CompressedImageFormats, ImageSampler, ImageType};
use bevy::prelude::*;
use bevy::text::FontSource;

/// The six typefaces of the glass kit, each its own handle: Barlow
/// Condensed SemiBold (captions, labels, world markers) and Bold
/// (headings), Barlow Regular (body) and Medium (emphasis), JetBrains Mono
/// Medium and Bold (numbers and timestamps only). The classic theme keeps
/// the IBM Plex faces its analysis screenshots were made with.
#[derive(Resource, Clone)]
pub struct UiFonts {
    pub body: Handle<Font>,
    pub strong: Handle<Font>,
    pub caption: Handle<Font>,
    pub display: Handle<Font>,
    pub mono: Handle<Font>,
    pub mono_bold: Handle<Font>,
}

const BODY: &[u8] = include_bytes!("../../assets/fonts/barlow/Barlow-Regular.ttf");
const STRONG: &[u8] = include_bytes!("../../assets/fonts/barlow/Barlow-Medium.ttf");
const CAPTION: &[u8] = include_bytes!("../../assets/fonts/barlow/BarlowCondensed-SemiBold.ttf");
const DISPLAY: &[u8] = include_bytes!("../../assets/fonts/barlow/BarlowCondensed-Bold.ttf");
const MONO: &[u8] = include_bytes!("../../assets/fonts/jetbrains-mono/JetBrainsMono-Medium.ttf");
const MONO_BOLD: &[u8] = include_bytes!("../../assets/fonts/jetbrains-mono/JetBrainsMono-Bold.ttf");
const CLASSIC_BODY: &[u8] =
    include_bytes!("../../assets/fonts/ibm-plex-sans/IBMPlexSans-Regular.ttf");
const CLASSIC_STRONG: &[u8] =
    include_bytes!("../../assets/fonts/ibm-plex-sans/IBMPlexSans-SemiBold.ttf");

impl FromWorld for UiFonts {
    fn from_world(world: &mut World) -> Self {
        let mut fonts = world.resource_mut::<Assets<Font>>();
        let mut add = |bytes: &[u8]| fonts.add(Font::from_bytes(bytes.to_vec()));
        if crate::palette::art() {
            Self {
                body: add(BODY),
                strong: add(STRONG),
                caption: add(CAPTION),
                display: add(DISPLAY),
                mono: add(MONO),
                mono_bold: add(MONO_BOLD),
            }
        } else {
            let body = add(CLASSIC_BODY);
            let strong = add(CLASSIC_STRONG);
            Self {
                body,
                caption: strong.clone(),
                display: strong.clone(),
                mono: strong.clone(),
                mono_bold: strong.clone(),
                strong,
            }
        }
    }
}

/// The face a text node uses.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Face {
    Body,
    Strong,
    /// Condensed SemiBold: captions and labels, usually tracked caps.
    Caption,
    /// Condensed Bold: headings.
    Display,
    /// Mono Medium: timestamps and small numbers.
    Mono,
    /// Mono Bold: big numbers.
    MonoBold,
}

impl UiFonts {
    pub fn handle(&self, face: Face) -> &Handle<Font> {
        match face {
            Face::Body => &self.body,
            Face::Strong => &self.strong,
            Face::Caption => &self.caption,
            Face::Display => &self.display,
            Face::Mono => &self.mono,
            Face::MonoBold => &self.mono_bold,
        }
    }

    pub fn font(&self, face: Face, size: f32) -> TextFont {
        TextFont {
            font: FontSource::Handle(self.handle(face).clone()),
            font_size: FontSize::Px(size),
            ..default()
        }
    }

    /// A text node: the value, its face, size and color.
    pub fn text(
        &self,
        value: impl Into<String>,
        face: Face,
        size: f32,
        color: Color,
    ) -> (Text, TextFont, TextColor) {
        (Text::new(value), self.font(face, size), TextColor(color))
    }
}

/// Put the body face in the default font's place, so text spawned without
/// a font (world labels, overlay tags) never falls back to Bevy's bundled
/// Fira Mono. Only the art theme does this: the classic theme keeps its
/// screenshots byte for byte.
pub fn replace_default_font(world: &mut World) {
    let mut fonts = world.resource_mut::<Assets<Font>>();
    let _ = fonts.insert(AssetId::default(), Font::from_bytes(BODY.to_vec()));
}

/// The icons of `assets/ui/icons.png`, in its grid order (the order of
/// `UI_ICONS` in `tools/viewer/build_atlas.py`, checked by a test).
#[derive(Clone, Copy, PartialEq, Eq, Debug, Hash)]
pub enum UiIcon {
    Thermal,
    Power,
    Biofilter,
    Energy,
    Cargo,
    Cryo,
    Xeno,
    Ore,
    Move,
    Gather,
    Process,
    Deposit,
    Repel,
    Message,
    Wait,
    Grazer,
    Stalker,
    Leviathan,
    Station,
    Integrity,
    Eye,
    Alert,
    Surveyor,
    Engineer,
    Biologist,
    Map,
    Clock,
    Pin,
    Radio,
    Play,
    Pause,
    Store,
    Take,
    Give,
    Note,
    Claim,
    Release,
    Share,
}

impl UiIcon {
    pub const ALL: [UiIcon; 38] = [
        UiIcon::Thermal,
        UiIcon::Power,
        UiIcon::Biofilter,
        UiIcon::Energy,
        UiIcon::Cargo,
        UiIcon::Cryo,
        UiIcon::Xeno,
        UiIcon::Ore,
        UiIcon::Move,
        UiIcon::Gather,
        UiIcon::Process,
        UiIcon::Deposit,
        UiIcon::Repel,
        UiIcon::Message,
        UiIcon::Wait,
        UiIcon::Grazer,
        UiIcon::Stalker,
        UiIcon::Leviathan,
        UiIcon::Station,
        UiIcon::Integrity,
        UiIcon::Eye,
        UiIcon::Alert,
        UiIcon::Surveyor,
        UiIcon::Engineer,
        UiIcon::Biologist,
        UiIcon::Map,
        UiIcon::Clock,
        UiIcon::Pin,
        UiIcon::Radio,
        UiIcon::Play,
        UiIcon::Pause,
        UiIcon::Store,
        UiIcon::Take,
        UiIcon::Give,
        UiIcon::Note,
        UiIcon::Claim,
        UiIcon::Release,
        UiIcon::Share,
    ];

    pub fn index(self) -> usize {
        self as usize
    }

    /// A reserve lane's icon.
    pub fn lane(lane: &str) -> UiIcon {
        match lane {
            "thermal" => UiIcon::Thermal,
            "power" => UiIcon::Power,
            _ => UiIcon::Biofilter,
        }
    }

    /// A fauna kind's icon.
    pub fn fauna(kind: &str) -> UiIcon {
        match kind {
            "stalker" => UiIcon::Stalker,
            "leviathan" => UiIcon::Leviathan,
            _ => UiIcon::Grazer,
        }
    }

    /// A scientist's role icon, by agent index.
    pub fn role(agent: usize) -> UiIcon {
        match agent % 4 {
            0 => UiIcon::Surveyor,
            1 => UiIcon::Engineer,
            2 => UiIcon::Biologist,
            _ => UiIcon::Map,
        }
    }
}

/// Small shapes from `assets/ui/frames/`.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Frame {
    /// A skewed cargo pip, filled or empty.
    PipOn,
    PipOff,
    /// A world marker or event diamond, open or filled.
    Diamond,
    DiamondOn,
}

const ICON_CELL: u32 = 64;
const ICON_COLUMNS: u32 = 8;

#[derive(Resource, Clone)]
pub struct UiArt {
    pub icons: Handle<Image>,
    pub icon_layout: Handle<TextureAtlasLayout>,
    /// The glass panels' tileable frost.
    pub frost: Handle<Image>,
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    pub rime: Handle<Image>,
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    pub thaw: Handle<Image>,
    /// Round role portraits (surveyor, engineer, biologist, cartographer), rendered from
    /// the suit GLBs by `tools/viewer/render_scientist_portraits.py`.
    portraits: [Handle<Image>; 4],
    /// Curie and Dewar, who speak from the station and are never on the map.
    #[cfg(feature = "expedition")]
    curie: Handle<Image>,
    #[cfg(feature = "expedition")]
    dewar: Handle<Image>,
    pip_on: Handle<Image>,
    pip_off: Handle<Image>,
    diamond: Handle<Image>,
    diamond_on: Handle<Image>,
}

pub(crate) fn png(images: &mut Assets<Image>, bytes: &[u8]) -> Handle<Image> {
    let image = Image::from_buffer(
        bytes,
        ImageType::Extension("png"),
        CompressedImageFormats::NONE,
        true,
        ImageSampler::linear(),
        RenderAssetUsages::default(),
    )
    .expect("bundled UI art decodes");
    images.add(image)
}

impl FromWorld for UiArt {
    fn from_world(world: &mut World) -> Self {
        let layout = TextureAtlasLayout::from_grid(
            UVec2::splat(ICON_CELL),
            ICON_COLUMNS,
            (UiIcon::ALL.len() as u32).div_ceil(ICON_COLUMNS),
            None,
            None,
        );
        let icon_layout = world
            .resource_mut::<Assets<TextureAtlasLayout>>()
            .add(layout);
        let mut images = world.resource_mut::<Assets<Image>>();
        let mut frost = Image::from_buffer(
            include_bytes!("../../assets/ui/frost.png"),
            ImageType::Extension("png"),
            CompressedImageFormats::NONE,
            true,
            ImageSampler::Descriptor(bevy::image::ImageSamplerDescriptor {
                address_mode_u: bevy::image::ImageAddressMode::Repeat,
                address_mode_v: bevy::image::ImageAddressMode::Repeat,
                ..bevy::image::ImageSamplerDescriptor::linear()
            }),
            RenderAssetUsages::default(),
        )
        .expect("bundled frost decodes");
        frost.asset_usage = RenderAssetUsages::default();
        Self {
            icons: png(&mut images, include_bytes!("../../assets/ui/icons.png")),
            icon_layout,
            frost: images.add(frost),
            #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
            rime: png(&mut images, include_bytes!("../../assets/ui/rime.png")),
            #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
            thaw: png(&mut images, include_bytes!("../../assets/ui/thaw.png")),
            portraits: [
                png(
                    &mut images,
                    include_bytes!("../../assets/ui/portrait_surveyor.png"),
                ),
                png(
                    &mut images,
                    include_bytes!("../../assets/ui/portrait_engineer.png"),
                ),
                png(
                    &mut images,
                    include_bytes!("../../assets/ui/portrait_biologist.png"),
                ),
                png(
                    &mut images,
                    include_bytes!("../../assets/ui/portrait_cartographer.png"),
                ),
            ],
            #[cfg(feature = "expedition")]
            curie: png(
                &mut images,
                include_bytes!("../../assets/ui/portrait_curie.png"),
            ),
            #[cfg(feature = "expedition")]
            dewar: png(
                &mut images,
                include_bytes!("../../assets/ui/portrait_dewar.png"),
            ),
            pip_on: png(
                &mut images,
                include_bytes!("../../assets/ui/frames/pip_on.png"),
            ),
            pip_off: png(
                &mut images,
                include_bytes!("../../assets/ui/frames/pip_off.png"),
            ),
            diamond: png(
                &mut images,
                include_bytes!("../../assets/ui/frames/diamond.png"),
            ),
            diamond_on: png(
                &mut images,
                include_bytes!("../../assets/ui/frames/diamond_on.png"),
            ),
        }
    }
}

impl UiArt {
    pub fn frame(&self, frame: Frame) -> Handle<Image> {
        match frame {
            Frame::PipOn => self.pip_on.clone(),
            Frame::PipOff => self.pip_off.clone(),
            Frame::Diamond => self.diamond.clone(),
            Frame::DiamondOn => self.diamond_on.clone(),
        }
    }

    /// An icon image, tinted.
    pub fn icon(&self, icon: UiIcon, tint: Color) -> ImageNode {
        ImageNode {
            color: tint,
            image: self.icons.clone(),
            texture_atlas: Some(TextureAtlas {
                layout: self.icon_layout.clone(),
                index: icon.index(),
            }),
            ..default()
        }
    }

    /// A scientist's round portrait, by agent index (the roles cycle).
    pub fn portrait(&self, agent: usize) -> Handle<Image> {
        self.portraits[agent % self.portraits.len()].clone()
    }

    /// The portrait of a speaker by name. None for a name without one, so
    /// that nobody speaks with another's face.
    #[cfg(feature = "expedition")]
    pub fn speaker(&self, name: &str) -> Option<Handle<Image>> {
        Some(match name {
            "Fourier" => self.portrait(0),
            "Kepler" => self.portrait(1),
            "Margulis" => self.portrait(2),
            "Wegener" => self.portrait(3),
            "Curie" => self.curie.clone(),
            "Dewar" => self.dewar.clone(),
            _ => return None,
        })
    }

    /// A shape image, tinted.
    pub fn shape(&self, frame: Frame, tint: Color) -> ImageNode {
        ImageNode {
            color: tint,
            image: self.frame(frame),
            image_mode: NodeImageMode::Stretch,
            ..default()
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    impl UiIcon {
        /// The file stem of the icon's source SVG.
        pub fn name(self) -> &'static str {
            match self {
                UiIcon::Thermal => "thermal",
                UiIcon::Power => "power",
                UiIcon::Biofilter => "biofilter",
                UiIcon::Energy => "energy",
                UiIcon::Cargo => "cargo",
                UiIcon::Cryo => "cryo",
                UiIcon::Xeno => "xeno",
                UiIcon::Ore => "ore",
                UiIcon::Move => "move",
                UiIcon::Gather => "gather",
                UiIcon::Process => "process",
                UiIcon::Deposit => "deposit",
                UiIcon::Repel => "repel",
                UiIcon::Message => "message",
                UiIcon::Wait => "wait",
                UiIcon::Grazer => "grazer",
                UiIcon::Stalker => "stalker",
                UiIcon::Leviathan => "leviathan",
                UiIcon::Station => "station",
                UiIcon::Integrity => "integrity",
                UiIcon::Eye => "eye",
                UiIcon::Alert => "alert",
                UiIcon::Surveyor => "surveyor",
                UiIcon::Engineer => "engineer",
                UiIcon::Biologist => "biologist",
                UiIcon::Map => "map",
                UiIcon::Clock => "clock",
                UiIcon::Pin => "pin",
                UiIcon::Radio => "radio",
                UiIcon::Play => "play",
                UiIcon::Pause => "pause",
                UiIcon::Store => "store",
                UiIcon::Take => "take",
                UiIcon::Give => "give",
                UiIcon::Note => "note",
                UiIcon::Claim => "claim",
                UiIcon::Release => "release",
                UiIcon::Share => "share",
            }
        }
    }

    /// The Rust icon order and the packed grid (icons.json) must agree, or
    /// every icon after a mismatch draws the wrong glyph.
    #[test]
    fn icon_order_matches_the_packed_grid() {
        let json: serde_json::Value =
            serde_json::from_str(include_str!("../../assets/ui/icons.json")).unwrap();
        let names: Vec<&str> = json["icons"]
            .as_array()
            .unwrap()
            .iter()
            .map(|v| v.as_str().unwrap())
            .collect();
        let ours: Vec<&str> = UiIcon::ALL.iter().map(|i| i.name()).collect();
        assert_eq!(names, ours);
        for (i, icon) in UiIcon::ALL.iter().enumerate() {
            assert_eq!(icon.index(), i);
        }
        assert_eq!(json["cell"], ICON_CELL);
        assert_eq!(json["columns"], ICON_COLUMNS);
    }

    #[test]
    fn items_and_fauna_have_icons() {
        assert_eq!(UiIcon::fauna("stalker"), UiIcon::Stalker);
        assert_eq!(UiIcon::role(3), UiIcon::Map);
        assert_eq!(UiIcon::role(4), UiIcon::Surveyor);
        assert_eq!(UiIcon::role(5), UiIcon::Engineer);
    }
}
