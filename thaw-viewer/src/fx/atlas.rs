//! Cells of `assets/fx/fx_atlas.png`, built by `tools/viewer/build_fx_atlas.py`.
//! The layout here mirrors that script's docstring.

/// Cells per atlas side.
const GRID: f32 = 8.0;
/// Half a texel of the 1024 px atlas, kept off each cell edge so linear
/// filtering never reads the neighbor.
const INSET: f32 = 0.5 / 1024.0;

/// One cell, or a 2 by 2 block of cells, of the atlas.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Cell {
    col: u8,
    row: u8,
    span: u8,
}

impl Cell {
    const fn at(col: u8, row: u8) -> Self {
        Cell { col, row, span: 1 }
    }

    const fn block(col: u8, row: u8) -> Self {
        Cell { col, row, span: 2 }
    }

    /// The cell's texture rectangle as [u0, v0, u1, v1], v down.
    pub fn uv(self) -> [f32; 4] {
        let u0 = self.col as f32 / GRID + INSET;
        let v0 = self.row as f32 / GRID + INSET;
        let u1 = (self.col + self.span) as f32 / GRID - INSET;
        let v1 = (self.row + self.span) as f32 / GRID - INSET;
        [u0, v0, u1, v1]
    }
}

/// A flipbook frame for `age` in [0, 1] from an eight-frame row.
fn flipbook(row: u8, age: f32) -> Cell {
    Cell::at(((age.clamp(0.0, 0.999) * 8.0) as u8).min(7), row)
}

pub fn smoke(age: f32) -> Cell {
    flipbook(0, age)
}

pub fn dust(age: f32) -> Cell {
    flipbook(2, age)
}

pub fn burst(age: f32) -> Cell {
    flipbook(3, age)
}

pub fn foam(age: f32) -> Cell {
    flipbook(6, age)
}

pub const STREAK: Cell = Cell::at(0, 1);
pub const GLINT: Cell = Cell::at(1, 1);

/// One of four shaded mineral chips.
pub fn chip(seed: u32) -> Cell {
    Cell::at(4 + (seed % 4) as u8, 1)
}

pub const SHADOW: Cell = Cell::block(0, 4);
pub const SELECT_RING: Cell = Cell::block(2, 4);
pub const THREAT_ZONE: Cell = Cell::block(4, 4);
pub const STRIKE_MARK: Cell = Cell::block(6, 4);

pub const SHOCK_RING: Cell = Cell::at(0, 7);
pub const WISP: Cell = Cell::at(2, 7);

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn cells_stay_inside_the_atlas() {
        for cell in [SHADOW, STRIKE_MARK, smoke(1.0), foam(0.0), chip(7), WISP] {
            let [u0, v0, u1, v1] = cell.uv();
            assert!(0.0 < u0 && u0 < u1 && u1 < 1.0);
            assert!(0.0 < v0 && v0 < v1 && v1 < 1.0);
        }
        assert_eq!(smoke(1.0), Cell::at(7, 0));
        assert_eq!(smoke(0.0), Cell::at(0, 0));
    }
}
