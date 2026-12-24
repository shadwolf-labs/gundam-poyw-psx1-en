-- Pointer screens: YM_DO="FRAME:BUTTON:HOLD,..." ; shots every YM_EVERY to YM_END, state/dump at the end (YM_SAVE, YM_DUMP).
local p = {}
for f, b, h in (os.getenv("YM_DO") or ""):gmatch("(%d+):(%u%w*):(%d+)") do p[#p+1] = { frame = tonumber(f), press = b, hold = tonumber(h) } end
local e = tonumber(os.getenv("YM_END") or "600"); local ev = tonumber(os.getenv("YM_EVERY") or "60")
for f = ev, e, ev do p[#p+1] = { frame = f, shot = string.format("s%05d", f) } end
if os.getenv("YM_DUMP") then p[#p+1] = { frame = e + 1, dump = "end" } end
if os.getenv("YM_SAVE") then p[#p+1] = { frame = e + 2, state = os.getenv("YM_SAVE") } end
for f, a, m, n in (os.getenv("YM_BP") or ""):gmatch("(%d+):(%x+):(%d+):(%d+)") do
  p[#p+1] = { frame = tonumber(f), bp = tonumber(a, 16), max = tonumber(m), a0bytes = tonumber(n) } end   -- needs YM_REDUX_ARGS="-interpreter -debugger"
-- YM_FILE=FILE:HEXADDR = our resident file put into an older state at frame 2 (test only)
for i, v in ipairs({ "YM_FILE", "YM_FILE2", "YM_FILE3" }) do
  local lf, la = (os.getenv(v) or ""):match("^(.*):(%x+)$")
  if lf then p[#p+1] = { frame = 1 + i, load = lf, addr = tonumber(la, 16) } end
end
p[#p+1] = { frame = e + 5, quit = true }
table.sort(p, function(a,b) return a.frame < b.frame end)
return p
