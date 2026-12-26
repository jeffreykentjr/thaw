//! The HUD's drawn shapes as one `UiMaterial` (`shapes.wesl`): the reserve
//! gauges' 270 degree arcs, the turn clock's ring with its tick marks, and
//! the hexagon command keys. bevy_ui has no arcs or polygons; a signed
//! distance field draws them, with their glow, on native, WebGPU and
//! WebGL2.

use bevy::asset::uuid_handle;
use bevy::prelude::*;
use bevy::render::render_resource::{AsBindGroup, ShaderType};
use bevy::shader::{Shader, ShaderRef};
pub use bevy::ui_render::prelude::MaterialNode;
use bevy::ui_render::prelude::{UiMaterial, UiMaterialPlugin};

use super::tokens::color;

const SHAPES_SHADER: Handle<Shader> = uuid_handle!("7d2c61a4-0b8e-4f5a-9e3c-5a1f8d0b2c47");

#[derive(ShaderType, Clone, Copy, Debug, Default, PartialEq)]
pub struct ShapeUniform {
    pub color: Vec4,
    pub track: Vec4,
    pub fill: Vec4,
    pub params: Vec4,
    pub extra: Vec4,
}

#[derive(Asset, TypePath, AsBindGroup, Clone, Debug)]
pub struct ShapeMaterial {
    #[uniform(0)]
    pub u: ShapeUniform,
}

impl UiMaterial for ShapeMaterial {
    fn fragment_shader() -> ShaderRef {
        ShaderRef::Handle(SHAPES_SHADER)
    }
}

fn linear(c: Color) -> Vec4 {
    Vec4::from_array(c.to_linear().to_f32_array())
}

impl ShapeMaterial {
    /// A 270 degree gauge arc at `value` (0 to 1).
    /// The track stays neutral in every state: a low reserve shows in its
    /// value and label, in amber, not in the track.
    pub fn gauge(value: f32, tint: Color) -> Self {
        let track = color::EDGE.with_alpha(0.14);
        ShapeMaterial {
            u: ShapeUniform {
                color: linear(tint),
                track: linear(track),
                fill: Vec4::ZERO,
                params: Vec4::new(0.0, value, 6.0, 0.0),
                extra: Vec4::ZERO,
            },
        }
    }

    /// The turn clock's ring at `value`, with four tick marks and a glow.
    pub fn ring(value: f32) -> Self {
        ShapeMaterial {
            u: ShapeUniform {
                color: linear(color::ICE),
                track: linear(color::EDGE.with_alpha(0.15)),
                fill: Vec4::ZERO,
                params: Vec4::new(1.0, value, 5.0, 4.0),
                extra: Vec4::new(0.0, 1.0, 0.0, 0.0),
            },
        }
    }

    /// The replay play button's progress ring: thin, with a soft glow and
    /// no ticks.
    pub fn progress_ring(value: f32) -> Self {
        let mut m = ShapeMaterial::ring(value);
        m.u.params.z = 2.5;
        m.u.params.w = 3.0;
        m.u.extra.y = 0.0;
        m
    }

    /// A command key's hexagon; `selected` lights its rim in ice with a glow.
    pub fn hex(selected: bool) -> Self {
        ShapeMaterial {
            u: ShapeUniform {
                color: linear(color::ICE),
                track: linear(color::EDGE.with_alpha(0.55)),
                fill: linear(super::tokens::glass::KEY_FILL),
                params: Vec4::new(2.0, 0.0, 0.0, 6.0),
                extra: Vec4::new(1.5, 0.0, if selected { 1.0 } else { 0.0 }, 0.0),
            },
        }
    }

    pub fn set_value(&mut self, value: f32) {
        self.u.params.y = value;
    }

    pub fn set_selected(&mut self, on: bool) {
        self.u.extra.z = if on { 1.0 } else { 0.0 };
    }

    /// The pointer lifts the fill even on a key whose rim is already lit.
    pub fn set_hovered(&mut self, on: bool) {
        self.u.fill = if on {
            linear(Color::srgba(0.10, 0.29, 0.36, 0.96))
        } else {
            linear(super::tokens::glass::KEY_FILL)
        };
    }

    /// A command key's resting rim opacity: 0 draws no rim (a disabled key).
    pub fn set_rim(&mut self, alpha: f32) {
        self.u.track.w = alpha;
    }
}

pub fn register(app: &mut App) {
    app.add_plugins(UiMaterialPlugin::<ShapeMaterial>::default());
    crate::asset_source::internal_shader(
        app,
        SHAPES_SHADER,
        "src/ui/shapes.wesl",
        crate::asset_source::embed_str!("src/ui/shapes.wesl"),
    );
}
