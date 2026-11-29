-- Boot test: no input, a screenshot every 4 seconds for 60 s; memory dump and save state at 60 s.
local p = {}
for t = 4, 60, 4 do p[#p + 1] = { frame = t * 60, shot = string.format("t%02d", t) } end
p[#p + 1] = { frame = 3600, dump = "t60", state = "t60" }
p[#p + 1] = { frame = 3601, quit = true }
return p
