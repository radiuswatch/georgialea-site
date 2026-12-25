# ViMax test (story -> storyboard planner), 2026-12-25

Open-source (MIT) planner: https://github.com/HKUDS/ViMax. Tested in a cloud sandbox only, never on the website or server.
Plan only: script, characters, scenes, shot list. No pictures or video were made (rendering needs a separate `render --confirm`).

## Setup (cloud session)
    git clone --depth 1 https://github.com/HKUDS/ViMax.git src && (cd src && uv tool install .)
    mkdir -p ws/configs && cp agent.local.yaml ws/configs/   # model settings, no key in it
    cd ws && export VIMAX_LLM_API_KEY=proxy-injected VIMAX_IMAGE_API_KEY=proxy-injected VIMAX_VIDEO_API_KEY=proxy-injected
    vimax cli plan idea2video --name NAME --text "STORY" --requirements "60-second kids mini drama, vertical 9:16" --style "bright 3D animated family film" --confirm
    vimax cli status --job JOB_ID        # files land in ws/.working_dir/<session>/idea2video/

The OpenRouter key is saved as a network secret for openrouter.ai on the clipnow.vip environment (Joseph's account, $10 credit added 2026-12-25).
The proxy adds it, so the env vars above are placeholders. Free ":free" models were all overloaded that night, so a paid model is used.

## Result of the first test
- Emma & Bailey snow story: 3 scenes, 14 shots, character sheet, dialogue. Cost $0.056 (openai/gpt-6.1-terra).
- Preview: appplanetusa.com/concepts/vimax-test/ (noindex).
- Notes: asked for 4-6 shots, made 14; one continuity slip (Emma holds cocoa in the bedroom in shot 1); it invents
  character looks, so our real Emma/Bailey references must be fed in before any picture is made.
- Pictures and clips would still be made in Spark Studios (rule 10), using this plan as the shot list.
