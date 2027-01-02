# LinkedIn data videos (Mr. Dixit's personal page)

`donut_timelapse.py` renders the house "time-lapse donut": one ring of 2 to 4 slices
moving through dated snapshots, big period label in the centre, one-line caption per
snapshot, timeline along the bottom, closing frame with "was X% in <first year>".
1080 x 1350, 30 fps, H.264, no audio, about 25 to 30 s. House colours from
`claude/linkedin-system.md` in the Project.

    python3 scripts/linkedin/donut_timelapse.py specs/<name>.json out.mp4 --stills /tmp/stills   # 4 check frames
    python3 scripts/linkedin/donut_timelapse.py specs/<name>.json out.mp4                        # full render (~90 s)

Shares in the spec are computed in code from the source figures, and each snapshot must
sum to 100 (the script refuses otherwise). Every caption must be checked against the data.
Example: `specs/india_power_capacity_2018_2026.json` (CEA installed capacity, 31 March 2018 to 30 Nov 2026).
