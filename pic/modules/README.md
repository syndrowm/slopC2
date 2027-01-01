# PIC modules

Included modules live here. Simple payload examples live in `../examples/`.

| Module | Path | Purpose |
|---|---|---|
| `inject` | `pic/modules/inject/` | Process injection PIC module (ABI v2: `u32 pid + u32 payload_len + payload`). Emitted by the teamserver build to `bin/inject-linux.bin` and `bin/inject-win.bin`. |

```sh
./bin/pic-emit --package pic/modules/inject --target linux \
  --out bin/inject-linux.bin --manifest bin/inject-linux.json
./bin/pic-emit --package pic/modules/inject --target windows \
  --out bin/inject-win.bin --manifest bin/inject-win.json
```
