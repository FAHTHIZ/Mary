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

return T
