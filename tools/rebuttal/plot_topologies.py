#!/usr/bin/env python3
"""Render compact SVG topology maps directly from episode TOML."""

from __future__ import annotations

import argparse
import html
from pathlib import Path

import toml

ROOT = Path(__file__).resolve().parents[2]
COLORS = {
    "geothermal_ore": "#d84a4a",
    "cryo_crystal": "#3876c4",
    "xenoflora_sample": "#3b9454",
}


def render(config_path: Path, output_path: Path) -> None:
    config = toml.load(config_path)
    zones = config["map"]["zones"]
    routes = config["map"]["routes"]
    resources = config.get("resources", [])
    by_zone = {}
    for resource in resources:
        by_zone.setdefault(resource["zone_id"], []).append(resource)

    xs = [float(zone["position"]["x"]) for zone in zones]
    ys = [float(zone["position"]["y"]) for zone in zones]
    width, height, pad = 760, 620, 70
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    def point(zone):
        x = float(zone["position"]["x"])
        y = float(zone["position"]["y"])
        sx = pad + (x - min_x) / max(1, max_x - min_x) * (width - 2 * pad)
        sy = height - pad - (y - min_y) / max(1, max_y - min_y) * (
            height - 2 * pad
        )
        return sx, sy

    zone_by_id = {zone["zone_id"]: zone for zone in zones}
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        (
            f'<text x="{width / 2}" y="28" text-anchor="middle" '
            'font-family="sans-serif" font-size="20" font-weight="700">'
            f"{html.escape(config_path.stem)}</text>"
        ),
    ]
    for route in routes:
        x1, y1 = point(zone_by_id[route["zone_a"]])
        x2, y2 = point(zone_by_id[route["zone_b"]])
        svg.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            'stroke="#8a8f98" stroke-width="3"/>'
        )

    for zone in zones:
        zone_id = zone["zone_id"]
        x, y = point(zone)
        fill = "#333333" if zone_id == config["outpost"]["zone_id"] else "#f4f5f7"
        svg.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="25" fill="{fill}" '
            'stroke="#222" stroke-width="2"/>'
        )
        text_fill = "white" if fill == "#333333" else "#111"
        svg.append(
            f'<text x="{x:.1f}" y="{y + 5:.1f}" text-anchor="middle" '
            f'font-family="sans-serif" font-size="15" font-weight="700" '
            f'fill="{text_fill}">Z{zone_id}</text>'
        )
        zone_resources = by_zone.get(zone_id, [])
        for index, resource in enumerate(zone_resources):
            dot_x = x - (len(zone_resources) - 1) * 8 + index * 16
            color = COLORS[resource["resource_type"]]
            svg.append(
                f'<circle cx="{dot_x:.1f}" cy="{y + 36:.1f}" r="6" fill="{color}"/>'
            )
        gates = sorted(
            {
                float(resource.get("requires_thaw_level", 0))
                for resource in zone_resources
                if float(resource.get("requires_thaw_level", 0)) > 0
            }
        )
        if gates:
            svg.append(
                f'<text x="{x:.1f}" y="{y - 34:.1f}" text-anchor="middle" '
                'font-family="sans-serif" font-size="11" fill="#8a4c00">'
                f"thaw &gt;= {min(gates):.1f}</text>"
            )

    legend = (
        '<circle cx="20" cy="595" r="6" fill="#d84a4a"/>'
        '<text x="32" y="599" font-family="sans-serif" font-size="12">Thermal</text>'
        '<circle cx="115" cy="595" r="6" fill="#3876c4"/>'
        '<text x="127" y="599" font-family="sans-serif" font-size="12">Power</text>'
        '<circle cx="205" cy="595" r="6" fill="#3b9454"/>'
        '<text x="217" y="599" font-family="sans-serif" font-size="12">Biofilter</text>'
    )
    svg.extend([legend, "</svg>"])
    output_path.write_text("\n".join(svg) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=ROOT / "rebuttal/evidence",
    )
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for name in ("route_phased", "route_interconnected"):
        output = args.out_dir / f"{name}_topology.svg"
        render(ROOT / "episodes" / f"{name}.toml", output)
        print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
