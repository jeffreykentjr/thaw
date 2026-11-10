//! Mip chains for the painted textures inside mesh GLBs.
//!
//! Bevy's glTF loader decodes an embedded PNG to a single level, so a 2k
//! painted atlas on a hut two hundred pixels wide would sparkle as the
//! camera moves. This builds the remaining levels on the CPU when such an
//! image arrives and switches its sampler to trilinear with anisotropy.
//! Palette atlases keep their nearest sampler and their single level: their
//! texels are swatches, and averaging neighbors would bleed colors.

use bevy::asset::AssetEvent;
use bevy::image::{ImageFilterMode, ImageSampler, ImageSamplerDescriptor};
use bevy::prelude::*;
use bevy::render::render_resource::{TextureDimension, TextureFormat};

/// Smallest side that gets a chain; below it the atlas is a swatch table.
const MIN_SIDE: u32 = 128;

/// Build mips for each newly loaded, linear-sampled RGBA8 texture that
/// comes out of a `mesh/*.glb`, from any asset source (embedded, a content
/// pack, or `--asset-override`).
pub fn add_mesh_texture_mips(
    mut events: MessageReader<AssetEvent<Image>>,
    server: Res<AssetServer>,
    mut images: ResMut<Assets<Image>>,
) {
    for event in events.read() {
        let (AssetEvent::Added { id } | AssetEvent::LoadedWithDependencies { id }) = event else {
            continue;
        };
        let from_mesh = server.get_path(*id).is_some_and(|path| {
            path.path().starts_with("mesh")
                && path.path().extension().is_some_and(|ext| ext == "glb")
        });
        if !from_mesh || !images.get(*id).is_some_and(wants_mips) {
            continue;
        }
        if let Some(mut image) = images.get_mut(*id) {
            give_mips(&mut image);
        }
    }
}

/// A single-level, power-of-two RGBA8 2D texture with a linear sampler.
fn wants_mips(image: &Image) -> bool {
    let d = &image.texture_descriptor;
    let linear = match &image.sampler {
        ImageSampler::Default => true,
        ImageSampler::Descriptor(s) => s.mag_filter == ImageFilterMode::Linear,
    };
    linear
        && d.mip_level_count == 1
        && d.dimension == TextureDimension::D2
        && d.size.depth_or_array_layers == 1
        && matches!(
            d.format,
            TextureFormat::Rgba8Unorm | TextureFormat::Rgba8UnormSrgb
        )
        && d.size.width >= MIN_SIDE
        && d.size.height >= MIN_SIDE
        && d.size.width.is_power_of_two()
        && d.size.height.is_power_of_two()
        && image
            .data
            .as_ref()
            .is_some_and(|data| data.len() == (d.size.width * d.size.height * 4) as usize)
}

fn give_mips(image: &mut Image) {
    let srgb = image.texture_descriptor.format == TextureFormat::Rgba8UnormSrgb;
    let (width, height) = (image.width() as usize, image.height() as usize);
    let Some(base) = image.data.take() else {
        return;
    };
    let levels = mip_chain(base, width, height, srgb);
    image.texture_descriptor.mip_level_count = levels.len() as u32;
    image.data = Some(levels.concat());
    let mut sampler = match &image.sampler {
        ImageSampler::Descriptor(s) => s.clone(),
        ImageSampler::Default => ImageSamplerDescriptor::linear(),
    };
    sampler.mag_filter = ImageFilterMode::Linear;
    sampler.min_filter = ImageFilterMode::Linear;
    sampler.mipmap_filter = ImageFilterMode::Linear;
    sampler.anisotropy_clamp = 8;
    image.sampler = ImageSampler::Descriptor(sampler);
}

/// Every level down to 1 x 1 by a 2 x 2 box filter. Color channels of an
/// sRGB image average in linear light; everything else averages directly.
fn mip_chain(base: Vec<u8>, width: usize, height: usize, srgb: bool) -> Vec<Vec<u8>> {
    let to_linear: Vec<f32> = (0..=255u8)
        .map(|v| Color::srgb_u8(v, 0, 0).to_linear().red)
        .collect();
    // Linear light back to an sRGB byte, by table: 4096 steps are finer
    // than a byte anywhere on the curve.
    let to_srgb: Vec<u8> = (0..4096)
        .map(|i| {
            let c = Color::linear_rgb(i as f32 / 4095.0, 0.0, 0.0)
                .to_srgba()
                .red;
            (c * 255.0).round() as u8
        })
        .collect();
    let mut levels = vec![base];
    let (mut w, mut h) = (width, height);
    while w > 1 || h > 1 {
        let (nw, nh) = ((w / 2).max(1), (h / 2).max(1));
        let src = levels.last().expect("at least one level");
        let mut out = vec![0u8; nw * nh * 4];
        for y in 0..nh {
            for x in 0..nw {
                let (x0, y0) = ((x * 2).min(w - 1), (y * 2).min(h - 1));
                let (x1, y1) = ((x * 2 + 1).min(w - 1), (y * 2 + 1).min(h - 1));
                let at = [(x0, y0), (x1, y0), (x0, y1), (x1, y1)];
                for c in 0..4 {
                    let texel = |(tx, ty): (usize, usize)| src[(ty * w + tx) * 4 + c];
                    out[(y * nw + x) * 4 + c] = if srgb && c < 3 {
                        let sum: f32 = at.iter().map(|&p| to_linear[texel(p) as usize]).sum();
                        to_srgb[((sum / 4.0) * 4095.0).round() as usize]
                    } else {
                        let sum: u32 = at.iter().map(|&p| texel(p) as u32).sum();
                        ((sum + 2) / 4) as u8
                    };
                }
            }
        }
        levels.push(out);
        (w, h) = (nw, nh);
    }
    levels
}

#[cfg(test)]
mod tests {
    use super::*;
    use bevy::asset::RenderAssetUsages;
    use bevy::render::render_resource::Extent3d;

    fn flat(width: u32, height: u32, texel: [u8; 4], format: TextureFormat) -> Image {
        Image::new_fill(
            Extent3d {
                width,
                height,
                depth_or_array_layers: 1,
            },
            TextureDimension::D2,
            &texel,
            format,
            RenderAssetUsages::default(),
        )
    }

    #[test]
    fn a_painted_atlas_gets_a_full_chain_that_keeps_its_color() {
        let mut image = flat(256, 128, [200, 120, 40, 255], TextureFormat::Rgba8UnormSrgb);
        image.sampler = ImageSampler::linear();
        assert!(wants_mips(&image));
        give_mips(&mut image);
        assert_eq!(image.texture_descriptor.mip_level_count, 9);
        let data = image.data.as_ref().unwrap();
        let expected: usize = (0..9)
            .map(|l| (256usize >> l).max(1) * (128usize >> l).max(1) * 4)
            .sum();
        assert_eq!(data.len(), expected);
        // A flat color stays that color at the last level.
        assert_eq!(&data[data.len() - 4..], &[200, 120, 40, 255]);
        let ImageSampler::Descriptor(sampler) = &image.sampler else {
            panic!("a descriptor sampler");
        };
        assert_eq!(sampler.mipmap_filter, ImageFilterMode::Linear);
        // Once is enough: a second pass leaves it alone.
        assert!(!wants_mips(&image));
    }

    #[test]
    fn srgb_color_averages_in_linear_light() {
        let mut image = flat(128, 128, [0, 0, 0, 255], TextureFormat::Rgba8UnormSrgb);
        image.sampler = ImageSampler::linear();
        // A black and white checker: the linear mean is 0.5, sRGB 188.
        let data = image.data.as_mut().unwrap();
        for y in 0..128 {
            for x in 0..128 {
                if (x + y) % 2 == 0 {
                    data[(y * 128 + x) * 4..(y * 128 + x) * 4 + 3].fill(255);
                }
            }
        }
        give_mips(&mut image);
        let data = image.data.as_ref().unwrap();
        let level1 = 128 * 128 * 4;
        assert!((data[level1] as i32 - 188).abs() <= 1, "{}", data[level1]);
    }

    #[test]
    fn palette_atlases_and_small_images_are_left_alone() {
        let mut nearest = flat(256, 256, [9, 9, 9, 255], TextureFormat::Rgba8UnormSrgb);
        nearest.sampler = ImageSampler::nearest();
        assert!(!wants_mips(&nearest));
        let mut small = flat(64, 64, [9, 9, 9, 255], TextureFormat::Rgba8UnormSrgb);
        small.sampler = ImageSampler::linear();
        assert!(!wants_mips(&small));
        let mut odd = flat(300, 300, [9, 9, 9, 255], TextureFormat::Rgba8Unorm);
        odd.sampler = ImageSampler::linear();
        assert!(!wants_mips(&odd));
    }
}
