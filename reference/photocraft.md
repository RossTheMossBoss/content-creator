# PhotoCraft from the command line (verified on PhotoCraft 0.24.3)

`"$PC"` (call from the Bash tool so single-quoted JSON survives).

```bash
P="$PC"
"$P" run --new '{"width":1080,"height":1080,"background":"#000000"}' --cmd <id> --params '<json>' ... --out out.png
"$P" run photo.jpg --cmd <id> --params '<json>' --out edited.jpg --quality 90
"$P" run art.psd --cmd ... --out art-v2.psd          # keep layers: save .psd or .pcraft
"$P" commands | grep -i <word>                      # 1000+ commands
"$P" commands <id>                                  # one command's parameters
"$P" info file.psd                                  # size, layers (JSON)
"$P" convert in.psd out.png
"$P" batch --help                                   # same actions on every image in a folder
```

Each command prints its JSON result (often `{"layer": id}`). PNG/JPG output flattens layers (a warning says so).

## Verified commands

- `file.new` params (for `--new`): `width, height, background ("white|black|transparent|#rrggbb"), resolution, mode`.
- `gradient.fill.create`: `{"from":[x,y],"to":[x,y],"style":"linear|radial|angle|reflected|diamond","stops":[[0,"#hex"],[1,"#hex"]],"opacity":100}`.
- `layer.newFillLayer.solidColor`: `{"color":"#rrggbb"}`.
- `type.create`: `{"x":px,"y":px (baseline),"text":"...","align":"left|center|right","font":"Arial-BoldMT","size":pt,"color":"#hex"}`,
  or `"box":[x,y,w,h]` for wrapped paragraph text.
- `layer.layerStyle.dropShadow` (on the active layer, e.g. right after `type.create`).

Other likely-useful ids (check params with `commands <id>` first): `shape.create`, `image.imageSize`,
`image.canvasSize`, `image.crop`, `layer.newAdjustmentLayer.curves|levels|hueSaturation|vibrance|exposure`,
`filter.blur.gaussianBlur`, `filter.sharpen.smartSharpen`, `select.subject`, `layer.layerStyle.stroke|outerGlow`,
`file.place` (put another image in as a layer).

## Thumbnail rules of thumb

1280x720 for YouTube, 1080x1080 square, 1080x1920 vertical. Big bold text (3-5 words), high contrast, a dark
gradient behind light text, keep text away from the bottom-right corner (YouTube's timestamp).
