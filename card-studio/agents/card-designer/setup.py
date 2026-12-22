#!/usr/bin/env python3
"""Create (or update) the Card Designer on Claude Managed Agents. Run once; safe to re-run.

  python3 -I agents/card-designer/setup.py

Needs ANTHROPIC_API_KEY (an environment variable of the clipnow.vip cloud environment; never in a file).
Saves the ids (not secret) to agents/managed-agents.json. Re-running after editing agent.md makes a new
agent version; sessions started afterwards use it.
"""
import json, os, sys
import anthropic

HERE = os.path.dirname(os.path.abspath(__file__))
IDS = os.path.join(os.path.dirname(HERE), "managed-agents.json")

ENV_CONFIG = {
    "type": "cloud",
    # Package registries for the tools below; Google Fonts so screenshots show the card's real fonts.
    "networking": {"type": "limited", "allow_package_managers": True, "allow_mcp_servers": False,
                   "allowed_hosts": ["fonts.googleapis.com", "fonts.gstatic.com"]},
    "packages": {"type": "packages",
                 "apt": ["chromium", "fonts-dejavu-core", "fonts-liberation"],
                 "pip": ["playwright", "pillow", "qrcode", "opencv-contrib-python-headless<5", "rembg[cpu]"]},
}

TOOLS = [{
    "type": "agent_toolset_20260401",
    "default_config": {"enabled": True, "permission_policy": {"type": "auto"}},
    # The designer works only from the order and the kit: no web.
    "configs": [{"name": "web_fetch", "enabled": False}, {"name": "web_search", "enabled": False}],
}]


def main():
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("ANTHROPIC_API_KEY is not set in this session (restart the session after adding it to the environment).")
    client = anthropic.Anthropic()
    ids = json.load(open(IDS)) if os.path.exists(IDS) else {}
    system = open(os.path.join(HERE, "agent.md")).read()

    if ids.get("environment_id"):
        client.beta.environments.update(ids["environment_id"], config=ENV_CONFIG)
    else:
        env = client.beta.environments.create(name="app-planet-card-designer", config=ENV_CONFIG)
        ids["environment_id"] = env.id

    if ids.get("card_designer_agent_id"):
        cur = client.beta.agents.retrieve(ids["card_designer_agent_id"])
        agent = client.beta.agents.update(cur.id, version=cur.version, system=system, tools=TOOLS,
                                          model="claude-opus-5-5")
    else:
        agent = client.beta.agents.create(name="App Planet Card Designer", model="claude-opus-5-5",
                                          system=system, tools=TOOLS,
                                          description="Designs one digital business card per order; Joseph approves every draft.")
    ids["card_designer_agent_id"] = agent.id
    ids["card_designer_version"] = agent.version
    with open(IDS, "w") as f:
        json.dump(ids, f, indent=1)
    print(f"environment {ids['environment_id']}  agent {agent.id} v{agent.version}  -> {IDS}")


if __name__ == "__main__":
    main()
