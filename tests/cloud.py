"""A pretend tonies cloud, answers shaped like the documented ones."""

import copy


class Resp:
    def __init__(s, status, body=None):
        s.status = status
        s.body = body

    async def json(s, content_type=None):
        if s.body is None:
            raise ValueError
        return copy.deepcopy(s.body)

    async def __aenter__(s):
        return s

    async def __aexit__(s, *a):
        pass


def ch(i, t, s):
    return {"id": i, "title": t, "file": "blob_" + i, "seconds": s, "transcoding": False}


class Cloud:
    def __init__(s):
        s.pw = "pw"
        s.tokens = set()
        s.n = 0
        s.logins = 0
        s.bedtimes = []
        s.log = []
        s.fail = None
        s.rich = True
        s.refresh_ok = True
        s.uploads = []
        s.boxes = [
            {
                "id": "AAAA1111",
                "macAddress": "909A771554EC",
                "name": "Rote Box",
                "maxVolume": 50,
                "maxHeadphoneVolume": 50,
                "ledLevel": "on",
                "tapDirection": "left",
                "accelerometerEnabled": True,
                "onlineState": "unsupported",
                "settingsApplied": True,
                "generation": "classic",
                "features": [],
                "firmwareVersion": "1779199517",
                "imageUrl": "https://cdn.tonies.de/a.png",
                "registeredAt": None,
            }
        ]
        s.creative = {
            "C1": {
                "id": "C1",
                "name": "Pirat",
                "live": False,
                "private": False,
                "imageUrl": "https://cdn.tonies.de/b.png",
                "transcodingErrors": [],
                "chapters": [ch("a", "Teil 10", 100), ch("b", "Teil 2", 300), ch("c", "Teil 1", 200)],
                "transcoding": False,
                "secondsPresent": 600,
                "secondsRemaining": 4800,
                "lastUpdate": "2026-12-01T10:00:00+00:00",
                "chaptersPresent": 3,
                "chaptersRemaining": 96,
            }
        }
        s.content = [
            {
                "id": f"T{i}",
                "title": f"Tonie {i}",
                "lock": False,
                "imageUrl": "https://cdn.tonies.de/c.png",
                "series": {"name": "Serie"},
                "languageName": "Deutsch",
                "salesId": "1",
                "chapters": [{"id": "x", "title": "K1", "seconds": 60.5}],
            }
            for i in range(130)
        ]
        s.notes = [{"id": "n1", "text": "Hallo", "read": False, "timestamp": "2026-12-01T10:00:00Z"}]

    def post(s, url, data=None, timeout=None, allow_redirects=True):
        if url.startswith("https://s3"):
            s.uploads.append(url)
            return Resp(204)
        assert allow_redirects is False
        s.log.append(data["grant_type"])
        if data["grant_type"] == "password":
            s.logins += 1
            if data["password"] != s.pw:
                return Resp(401, {"error": "invalid_grant"})
        elif not s.refresh_ok:
            return Resp(400, {"error": "invalid_grant"})
        s.n += 1
        t = f"t{s.n}"
        s.tokens.add(t)
        return Resp(200, {"access_token": t, "refresh_token": "r", "expires_in": 300})

    def request(s, m, url, headers, json=None, timeout=None):
        p = url.split("/v2", 1)[1]
        s.log.append((m, p, json))
        if headers["Authorization"].split()[1] not in s.tokens:
            return Resp(401, {})
        if s.fail:
            return Resp(s.fail, {})
        P = p.strip("/").split("/")
        if p == "/me":
            return Resp(200, {"uuid": "u1"})
        if p == "/households":
            return Resp(200, [{"id": "H1", "name": "Zuhause"}])
        if p == "/notifications":
            return Resp(200, s.notes)
        if p == "/file":
            return Resp(
                200,
                {
                    "request": {"url": "https://s3.example/", "fields": {"key": "k", "policy": "p"}},
                    "fileId": f"f{len(s.uploads) + 1}",
                },
            )
        if p.startswith("/notifications/"):
            s.notes[0].update(json)
            return Resp(200, s.notes[0])
        if p.endswith("/bedtime-schedules"):
            if m == "POST":
                s.bedtimes.append({"id": f"B{len(s.bedtimes) + 1}", **json})
            return Resp(200, s.bedtimes)
        if "/bedtime-schedules/" in p:
            if m == "DELETE":
                s.bedtimes = [b for b in s.bedtimes if b["id"] != P[-1]]
            else:
                next(b for b in s.bedtimes if b["id"] == P[-1]).update(json)
            return Resp(204)
        if p.startswith("/playback-info/"):
            return Resp(200, {"status": "available", "title": "Gekauft", "chapters": [{"title": "Eins", "seconds": 60}, {"title": "Zwei", "seconds": 90}]})
        if p.endswith("/tonieboxes"):
            return Resp(200, s.boxes)
        if "/tonieboxes/" in p:
            box = next(b for b in s.boxes if b["id"] == P[3])
            box.update(json, settingsApplied=False)
            return Resp(200, box)
        if p.endswith("/creativetonies"):
            return Resp(200, list(s.creative.values()))
        if p.endswith("/chapters"):
            t = s.creative[P[3]]
            t["chapters"].append(ch(json["file"], json["title"], 0))
            t["transcoding"] = True
            return Resp(200, t)
        if "/creativetonies/" in p:
            t = s.creative[P[3]]
            if m == "PATCH":
                assert all("title" in c and "file" in c for c in json.get("chapters", []))
                t.update(json)
                if "chapters" in json:
                    t["transcoding"] = True
            return Resp(200, t)
        if "/contenttonies/" in p:
            return Resp(204)
        if p == "/graphql":
            if "myContentTonies" in json["query"]:
                if not s.rich:
                    return Resp(200, {"data": None, "errors": [{"message": "no"}]})
                a = int(json["variables"]["cursor"] or 0)
                part = s.content[a : a + 100]
                return Resp(
                    200,
                    {
                        "data": {
                            "myContentTonies": {
                                "pageInfo": {"hasNextPage": a + 100 < len(s.content), "endCursor": str(a + 100)},
                                "edges": [{"node": {**t, "householdId": "H1"}} for t in part],
                            }
                        }
                    },
                )
            return Resp(
                200,
                {
                    "data": {
                        "households": [
                            {
                                "id": "H1",
                                "contentTonies": [
                                    {
                                        **{k: v for k, v in t.items() if k != "chapters"},
                                        "tune": {"item": {"title": "Tune X"}} if t["id"] == "T3" else None,
                                    }
                                    for t in s.content
                                ],
                                "creativeTonies": [{"id": "C1", "tune": None}],
                            }
                        ]
                    }
                },
            )
        return Resp(404, {})

V2 = {
    "id": "BBBB2222", "macAddress": "A0B1C2D3E4F5", "name": "Neue Box", "generation": "tng",
    "features": ["tngSettings", "onlineState", "sleepTimerAlarm"], "maxVolume": 74, "maxHeadphoneVolume": 60,
    "lightringBrightness": 80, "bedtimeLightringBrightness": 10, "bedtimeLightringColor": "#ab5f12",
    "bedtimeMaxVolume": 30, "bedtimeMaxHeadphoneVolume": 30, "skippingEnabled": True, "skippingDirection": "right",
    "scrubbingEnabled": True, "ageMode": "3+", "settingsApplied": True, "onlineState": "connected",
    "firmwareVersion": "1.6.28", "timezone": "Europe/Berlin", "imageUrl": "https://cdn.tonies.de/d.png",
}
