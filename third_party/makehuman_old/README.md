# MakeHuman old-age macro targets (CC0 1.0)

The VICTUS character pipeline (`VICTUS/third_party/makehuman`) vendors only the young (25-year)
macro targets. Mary is 67, so `tools/make_mary.py` blends these old (90-year) targets in with the
documented MakeHuman age weighting (age 0.5 = 25 years, 1.0 = 90 years; 67 years = 0.823).

- Upstream: https://github.com/makehumancommunity/makehuman
- Commit: `a8bc2d54ff0ac92e78ff71431b1023eda42bf482` (2024-06-26), the same commit VICTUS vendors
- Path: `makehuman/data/targets/macrodetails/`
- Licence: CC0 1.0 Universal for the assets (upstream `LICENSE.md` section C: "Targets and
  modifiers ... have been released under CC0 1.0 Universal"). No MakeHuman program code is used.
- Modifications: none. Each file is gzip-compressed (`gzip -9n`); `gzip -d` restores the upstream bytes.

| File | Use |
|---|---|
| `universal-female-old-{min,average}muscle-{min,average}weight.target.gz` | body macro, old |
| `caucasian-female-old.target.gz` | Slovak-American, old |
