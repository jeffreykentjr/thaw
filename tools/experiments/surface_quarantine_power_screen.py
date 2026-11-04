#!/usr/bin/env python3
"""Run the fresh-seed lower-power-drain quarantine reference screen locally."""
import surface_quarantine_screen as screen

screen.SEEDS = tuple(range(7601, 7631))
screen.WORLDS = ('corr_quarantine_power_dev', 'corr_quarantine_power_null_dev')
screen.PRODUCER_PATHS += ('tools/experiments/surface_quarantine_power_screen.py',)

if __name__ == '__main__':
    screen.main()
