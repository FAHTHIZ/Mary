-- Her face (scripts/mary_face.luau, R16-6).
local F = require("scripts/mary_face")
local MOUTH = require("scripts/data/mary_mouth")
local T = {}

local function base(extra)
    local s = { alive = true, breathing = "normal", pain = 0, tracks = MOUTH }
    for k, v in extra or {} do s[k] = v end
    return s
end

function T.every_shape_is_present_and_in_range()
    for _, s in { base(), base({ pain = 1, breath_u = 0.2 }), base({ alive = false, dead_t = 99 }),
                  base({ breathing = "agonal", breath_u = 0.3 }), base({ speak = { id = "mary_pain", t = 0.5 } }) } do
        local w = F.weights(s)
        for _, n in F.SHAPES do
            assert(type(w[n]) == "number", n)
            assert(w[n] >= 0 and w[n] <= 1, n .. " = " .. w[n])
        end
    end
end

function T.no_pain_no_grimace_and_pain_shows_more_on_her_left()
    local w0 = F.weights(base({ pain = 0.2 }))
    assert(w0.browInnerUp == 0 and w0.noseSneer == 0, "below PAIN_FROM the face is at rest")
    local w = F.weights(base({ pain = 1 }))
    assert(w.browInnerUp > 0.6 and w.noseSneer > 0.3)
    assert(w.browDown_L == w.browDown_R, "a central palsy spares the forehead")
    assert(w.eyeSquint_L > w.eyeSquint_R, "the right lower face is weak")
    assert(w.mouthStretch_L > 0)
end

function T.the_look_takes_the_pain_out_of_her_face()
    local w = F.weights(base({ pain = 1, lucid = true }))
    assert(w.noseSneer == 0 and w.eyeSquint_L == 0)
    assert(w.eyeWide >= 0.3)
end

function T.agonal_breathing_drops_the_jaw_on_the_gasp()
    local rest = F.weights(base({ breathing = "agonal", breath_u = nil }))
    local gasp = F.weights(base({ breathing = "agonal", breath_u = 0.39 }))
    assert(gasp.jawOpen > 0.7 and rest.jawOpen < 0.2)
end

function T.her_weak_cheek_puffs_on_the_breath_out_only()
    local inn = F.weights(base({ breath_u = 0.2 }))
    local out = F.weights(base({ breath_u = 0.7 }))
    assert(inn.cheekPuff_R == 0 and out.cheekPuff_R > 0.4)
    assert(F.weights(base({ breathing = "rattle", breath_u = 0.7 })).cheekPuff_R == 0, "the rattle is open-mouthed")
end

function T.her_phrase_is_lip_synced_from_the_recording()
    assert(MOUTH.mary_pain and #MOUTH.mary_pain.jaw > 60, "about 3 s at 30 fps")
    local peak_j, peak_p = 0, 0
    for i = 0, 90 do
        local w = F.weights(base({ speak = { id = "mary_pain", t = i / 30 } }))
        peak_j, peak_p = math.max(peak_j, w.jawOpen), math.max(peak_p, w.mouthPucker)
    end
    assert(peak_j > 0.3, "the jaw opens on 'that'")
    assert(peak_p > 0.6, "the lips round on 'who's'")
    local after = F.weights(base({ speak = { id = "mary_pain", t = 10 } }))
    assert(after.mouthPucker == 0, "the track ends")
    local j, p = F.mouth(MOUTH, "no_such_line", 0.5)
    assert(j == 0 and p == 0)
end

function T.blinks_are_slow_and_seldom()
    assert(F.blink_curve(nil) == 0 and F.blink_curve(-1) == 0)
    assert(math.abs(F.blink_curve(F.BLINK_SECONDS / 3) - 1) < 1e-6, "shut a third of the way in")
    assert(F.blink_curve(F.BLINK_SECONDS) == 0)
    assert(F.next_blink(0, 0) >= 5 and F.next_blink(1, 0) <= 12)
    assert(F.next_blink(0.5, 1) > F.next_blink(0.5, 0), "fewer in pain")
    local w = F.weights(base({ closed = true }))
    assert(w.eyeBlink_L == 1 and w.eyeBlink_R == 1)
end

function T.after_death_the_jaw_falls_unless_supported()
    local w0 = F.weights(base({ alive = false, dead_t = 0 }))
    local w1 = F.weights(base({ alive = false, dead_t = 15 }))
    local w2 = F.weights(base({ alive = false, dead_t = 60 }))
    assert(w0.jawOpen == 0 and w1.jawOpen > 0.3 and math.abs(w2.jawOpen - F.JAW_DEAD) < 1e-6)
    assert(F.weights(base({ alive = false, dead_t = 60, jaw_supported = true })).jawOpen == 0, "the rolled towel (G-29)")
    assert(w2.browInnerUp == 0 and w2.eyeBlink_L == 1)
end

function T.only_real_changes_are_written()
    local a = F.weights(base())
    local all = F.changed(nil, a)
    assert(#all == #F.SHAPES, "the first frame writes every shape")
    assert(#F.changed(a, a) == 0)
    local b = table.clone(a)
    b.jawOpen = a.jawOpen + F.CHANGE * 0.5
    assert(#F.changed(a, b) == 0, "below the threshold")
    b.jawOpen = a.jawOpen + F.CHANGE * 2
    assert(#F.changed(a, b) == 1)
end

return T
