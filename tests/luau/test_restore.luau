-- Crash recovery of per-script state (scripts/state.luau keep / save_scripts / apply_scripts).
local S = require("scripts/state")
local T = {}

local function fake(id, value)
    local inst = { entity = { valid = true, id = id, name = id }, v = value }
    function inst:save_state() return { v = self.v } end
    function inst:load_state(d) self.v = d.v end
    return inst
end

function T.snapshot_carries_script_states_and_restore_hands_them_back()
    S.savers = {}
    local a, b = fake("towel-1", "carried"), fake("tub", "running")
    S.keep(a) S.keep(b)
    local snap = S.snapshot()
    assert(snap.scripts["towel-1"].v == "carried" and snap.scripts["tub"].v == "running")
    a.v, b.v = "loose", "dry"
    S.restore(snap)
    assert(S.scripts == nil, "the script states do not leak into State")
    assert(S.apply_scripts() == 2)
    assert(a.v == "carried" and b.v == "running")
    assert(S.pending_scripts == nil)
    S.savers = {}
end

function T.a_failing_load_does_not_stop_the_others()
    S.savers = {}
    local a, b = fake("a", 1), fake("b", 2)
    function a:load_state() error("boom") end
    S.keep(a) S.keep(b)
    S.pending_scripts = { a = { v = 9 }, b = { v = 7 }, gone = { v = 1 } }
    assert(S.apply_scripts() == 1)
    assert(b.v == 7)
    S.savers = {}
end

function T.care_progress_survives_continue()
    S.savers = {}
    S.turns, S.has_dressing, S.sober_spoken_stage = 2, true, 3
    local snap = S.snapshot()
    S.turns, S.has_dressing, S.sober_spoken_stage = 0, false, 0
    S.restore(snap)
    assert(S.turns == 2 and S.has_dressing == true and S.sober_spoken_stage == 3)
    S.pending_scripts = nil
end

return T
