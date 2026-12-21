# Choosing tools by task

The [20-resource collection from Tiv](https://tivollem.com/res/9qagqmj/guide) inspired this map. Follow [routing](routing.md) for the executable decisions. A catalog entry is neither an installation instruction nor proof that a tool is available. Some resources point to the same repository. Preserve local project choices, use one primary renderer and load additional layers only for a concrete shot.

| Resource | Role | Decision |
|---|---|---|
| [Codex](https://github.com/openai/codex) | Host | Run the skill in the active agent. Codex is one supported host. |
| [OpenAI plugins](https://github.com/openai/plugins) | Optional | Find a connector only when the task needs it. |
| [ImageGen](https://github.com/openai/skills/tree/main/skills/.system/imagegen) | Optional | Generate a missing background or cutout with authorization. Mark news reconstructions. |
| [LottieFiles Motion Design](https://github.com/LottieFiles/motion-design-skill) | Method | Stage the subject, stagger support and settle before the next line. No runtime required. |
| [AffectUI](https://github.com/flohoeller/affectui) | Outside the render | Show workflow state in an agent dashboard. |
| [Remotion](https://github.com/remotion-dev/remotion) | Engine | Preserve an existing React video project. Check the Remotion license for your use. |
| [Plugin de Remotion](https://github.com/openai/plugins/tree/main/plugins/remotion) | Optional | Use only for an existing or explicitly selected Remotion workflow. |
| [HyperFrames](https://github.com/openai/plugins/tree/main/plugins/hyperframes) | Engine | Editable HTML/SVG timeline. Check the local launcher and Node. |
| [Sora Sample App](https://github.com/openai/openai-sora-sample-app) | Reference only | The original Sora models were retired. Do not route production to this sample. |
| [Three.js](https://github.com/mrdoob/three.js) | Layer | Use a camera, lighting or a GLB when the shot needs depth. Keep the primary renderer. |
| [GSAP](https://github.com/greensock/GSAP) | Layer | Use a paused timeline for staggered motion and seek by frame. |
| [Motion](https://github.com/motiondivision/motion) | Optional | Use for interaction inside an existing React UI, where that is the subject. |
| [Shap-E](https://github.com/openai/shap-e) | Experiment | Prototype an object. Verify scale, materials and shape before any product shot. |
| [Game Studio](https://github.com/openai/plugins/tree/main/plugins/game-studio) | Separate project | Only for a requested playable browser experience. |
| [Figma](https://github.com/openai/plugins/tree/main/plugins/figma) | Design source | Read an authorized design file when it exists. |
| [Hatch Pet](https://github.com/openai/skills/tree/main/skills/.curated/hatch-pet) | Separate project | Only for an original mascot brief. |
| [Speech](https://github.com/openai/skills/tree/main/skills/.curated/speech) | Method | Use casting instructions. Recheck the supported speech model and cost before any live call. |
| [openai.fm](https://github.com/openai/openai-fm) | Reference only | Compare delivery of the same line across voices. This demo uses a service. |
| [Whisper](https://github.com/openai/whisper) | QA | Compare captions with independent speech recognition. The optional local backend uses faster-whisper. |
| [Apps SDK](https://github.com/openai/openai-apps-sdk-examples) | Separate project | Consider when a user specifically wants a ChatGPT application. |

For service examples, verify the current [model lifecycle](https://developers.openai.com/api/docs/deprecations) and [speech guidance](https://developers.openai.com/api/docs/guides/text-to-speech). The planner does not connect to these services. Review [Remotion licensing](https://www.remotion.dev/license) before commercial use.
