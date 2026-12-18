-- Subtitles drop the voice pipeline's performance tags.
local Voice = require("scripts/voice")
local T = {}

function T.pause_tags_are_removed()
    assert(Voice.subtitle_text("...no, she doesn't know me, June. [pause 300] She called me Daddy tonight.")
        == "...no, she doesn't know me, June. She called me Daddy tonight.")
end

function T.leading_and_inline_tags_are_removed()
    assert(Voice.subtitle_text("[whisper] Who's that? [breath]") == "Who's that?")
    assert(Voice.subtitle_text("Mom [shaky] , it's me.") == "Mom, it's me.")
end

function T.plain_text_is_unchanged()
    assert(Voice.subtitle_text("Palko.") == "Palko.")
end

function T.far_lines_are_not_captioned()
    local here = vector.create(0, 0, 0)
    assert(Voice.audible(nil, here), "a line with no position is always captioned")
    assert(Voice.audible(vector.create(5, 3, 0), here))
    assert(not Voice.audible(vector.create(0, -2, 15), here), "Mary upstairs, Paul in the far yard")
end

return T
