# Can AI watch videos?

**Can AI watch a video? Yes. ChatGPT, Claude Code, Gemini and Grok all took a video file and answered questions about it. What most of them miss is what a person means by "this one".**

So this test asks about that. Someone reviews a website for five minutes, clicks on things, and says little more than "this, out" or "use this picture, on here". They ask for 12 changes. Which ones does each AI get right?

We asked each AI twice: once with the plain video, and once with what [Clipy](https://github.com/clipy-recorder/clipy) saves with a recording, which is the same video plus the words, every click and a few pictures.

## Results

Changes understood, out of 12. December 25, 2026, one run each.

| | Plain video | With Clipy |
|---|:---:|:---:|
| Claude Code 2.1.358 | 11 | **12** |
| ChatGPT (Medium) | 10 | **12** |
| Grok (free, Fast) | 5 | **8** |
| Gemini (Pro plan, Auto) | 5 | 5 |

- **It was quicker where we could time it.** Claude Code took 1 min 14 s with Clipy and 4 min 58 s without. ChatGPT took 40 s with and 2 min 48 s without.
- **It needed fewer pictures.** Claude Code looked at 31 frames with Clipy and 66 without.
- **It didn't help Gemini.** Gemini got 5 both ways, and not the same 5.
- **Clipy's files alone, without the video, got 8 of 12** in Claude Code. Clipy had saved no picture of two of the six pages, so Claude Code knew where the person clicked but not on what.

[results.md](results.md) lists the 12 changes and every miss.

## Try it yourself

1. Start a new chat with no memory, and attach [recording/review.mp4](recording/review.mp4).
2. Ask the question in [question.txt](question.txt), word for word.
3. In another new chat, attach the files in [recording/clipy](recording/clipy), put "Start with recording.arec." before the question, and ask again. If a chat won't take the `.arec` file, rename it to `.md`, as we did.
4. Compare both answers with [results.md](results.md).

Got a result for another AI, or a different one for these? Open an issue with the full answer and the date.

## What to know before you quote this

- **Clipy's makers ran it and scored it.** The 12 changes were written down before any AI saw the recording.
- **One recording, one run each.** A second run can come out a point or two different.
- **The person is made up.** A script moved a real pointer and clicked, and a computer voice spoke. The café and its site are invented. [make](make) has the site, the script and the recorder.
- **We fixed the recording once.** The picture ran 2.3 seconds behind the voice, so we moved it back in step and took Clipy's ten pictures again at the same times. On the uncorrected one, Claude Code got 11 both ways, and 8 from Clipy's files alone.
- **This is Clipy's free local mode,** with no AI model of its own switched on. It keeps at most eight click pictures per recording, which is why two pages had none.
- **The chat apps got a slightly smaller copy** of the same video, and took Clipy's files as 13 attachments, without the ones that only repeat the others.
- **Not tested:** Perplexity, Copilot, long meetings, films, or anything over five minutes.

We first tried [six short clips](short-clips) with no clicks in them, like a cup game and a count of ducks, three runs each. Claude Code got 18 of 18, and Gemini and Grok got 10 of 18. Clipy's files alone got 0 of 6, because there were no clicks to save and it kept only three pictures per clip. If your video has nobody pointing at things, give the AI the video.

## License

[Apache 2.0](LICENSE). The voice was made with [Piper](https://github.com/rhasspy/piper) from the LibriTTS voices (CC BY 4.0).

Clipy is an open source screen recorder, made so that AI can follow what you show it: [github.com/clipy-recorder/clipy](https://github.com/clipy-recorder/clipy).
