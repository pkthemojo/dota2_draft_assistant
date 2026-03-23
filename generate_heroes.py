import json
import pathlib


HEROES_SOURCE_PATH = r"C:\Users\puran\.cursor\projects\f-coding-project-puranjay-dota-2-draft-assistant\agent-tools\fcdce3a1-7149-4f24-ac11-5dd7bfe17e11.txt"


def main() -> None:
    with open(HEROES_SOURCE_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    heroes = []
    for h in data:
        roles = h.get("roles", []) or []
        localized = h.get("localized_name")
        if not localized:
            continue

        if "Support" in roles:
            primary_role = "soft_support"
            hero_roles = ["soft_support", "hard_support"]
            lanes = ["safe", "offlane"]
            tags = ["support"]
        else:
            primary_role = "carry"
            hero_roles = ["carry"]
            lanes = ["safe", "mid", "offlane"]
            tags = ["core"]

        heroes.append(
            {
                "name": localized,
                "primary_role": primary_role,
                "roles": hero_roles,
                "lanes": lanes,
                "tags": tags,
            }
        )

    path = pathlib.Path("draft_assistant/data/heroes.json")
    path.write_text(json.dumps(heroes, indent=2), encoding="utf-8")
    print(f"Wrote {len(heroes)} heroes to {path}")


if __name__ == "__main__":
    main()

