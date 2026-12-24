# The research behind academic-humanizer

Read this only if the user asks why the skill will not promise a detector score, or why it treats formal English with care.

| Finding | Source | How the skill uses it |
|---|---|---|
| GPT detectors misclassified over half of the TOEFL essays written by non-native English speakers as AI-written, while essays by US eighth graders were judged accurately. Simple word-choice changes moved the scores a lot in both directions. | Liang et al. (2023) | Plain or formal second-language English is treated as the student's voice, not as a tell. The skill never promises a score. |
| Fourteen detection tools tested on human, machine and edited texts were "neither accurate nor reliable", and leaned towards calling text human. | Weber-Wulff et al. (2023) | Detector output is feedback to look at, not a verdict. The feedback step rewrites only flagged parts, and the report suggests declaring AI use where the course asks. |
| OpenAI withdrew its own AI text classifier in July 2023 because of its low accuracy. | OpenAI (2023) | Same as above. |
| The writing tells in `patterns.md` (staged contrasts, triads, inflated significance, chatbot leftovers) come from editors who clean up AI text on Wikipedia, and they shift with each model release. | Wikipedia: Signs of AI writing | The skill edits for clear, specific prose, which reads better whether or not a detector is involved. |

## References

- Liang, W., Yuksekgonul, M., Mao, Y., Wu, E., & Zou, J. (2023). GPT detectors are biased against non-native English writers. *Patterns, 4*(7), 100779. https://doi.org/10.1016/j.patter.2023.100779
- Weber-Wulff, D., Anohina-Naumeca, A., Bjelobaba, S., Foltýnek, T., Guerrero-Dib, J., Popoola, O., Šigut, P., & Waddington, L. (2023). Testing of detection tools for AI-generated text. *International Journal for Educational Integrity, 19*, 26. https://doi.org/10.1007/s40979-023-00146-z
- OpenAI. (2023, January 31; updated July 20, 2023). New AI classifier for indicating AI-written text. https://openai.com/index/new-ai-classifier-for-indicating-ai-written-text/
- WikiProject AI Cleanup. Signs of AI writing. Wikipedia. https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing

A caution worth keeping: these studies tested specific tools at specific times. Detectors change, so no result here proves what a given tool will say today.
