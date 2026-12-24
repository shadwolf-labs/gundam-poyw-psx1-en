-- From power-on: START through title and mode menu into original mode, wait out the story scene, stage menu.
-- YM_END = last frame (default 12000), YM_EVERY = screenshot step
local e, s = tonumber(os.getenv("YM_END") or "12000"), tonumber(os.getenv("YM_EVERY") or "600")
local p = {}
for f = 1500, 2700, 60 do p[#p+1] = { frame = f, press = "START" } end
for f = 1200, e - 1, s do p[#p+1] = { frame = f + 30, shot = string.format("s%05d", f + 30) } end
p[#p+1] = { frame = e, state = "e" }
p[#p+1] = { frame = e + 1, dump = "end" }
p[#p+1] = { frame = e + 2, vdump = "end" }
p[#p+1] = { frame = e + 4, quit = true }
table.sort(p, function(a,b) return a.frame < b.frame end)
return p
