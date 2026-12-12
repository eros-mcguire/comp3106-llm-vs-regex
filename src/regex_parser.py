"""Hand-written regex parsers (strict baseline 1, fuzzy baseline 2).

Written using only data/dev.jsonl (50 utterances per intent sampled from the
SNIPS train split) and then frozen before any test file was opened.
Keyword lists are slot values seen in the dev split, plus two public
gazetteers that contain no test data (country names from pycountry, US states).

Both parsers share every pattern. The fuzzy parser wraps trigger words and
keyword lists in bounded edit-distance groups of the third-party `regex`
module, e.g. (?:weather){e<=1}; everything else is identical, so any accuracy
difference is due to typo tolerance alone.
"""
import regex as re
import pycountry

# --------------------------------------------------------------- word lists
NUMW = ("zero one two three four five six seven eight nine ten eleven twelve thirteen "
        "fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty "
        "sixty seventy eighty ninety hundred").split()
UNITS = "seconds? minutes? hours? days? weeks? months? years? decades?".split()
MONTHS = ("january february march april may june july august september october november "
          "december jan feb mar apr jun jul aug sep sept oct nov dec").split()
DAYS = "monday tuesday wednesday thursday friday saturday sunday".split()
ORD = ("first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth "
       "thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth "
       "twentieth thirtieth").split()

US_STATES = ["alabama", "alaska", "arizona", "arkansas", "california", "colorado",
             "connecticut", "delaware", "florida", "georgia", "hawaii", "idaho", "illinois",
             "indiana", "iowa", "kansas", "kentucky", "louisiana", "maine", "maryland",
             "massachusetts", "michigan", "minnesota", "mississippi", "missouri", "montana",
             "nebraska", "nevada", "new hampshire", "new jersey", "new mexico", "new york",
             "north carolina", "north dakota", "ohio", "oklahoma", "oregon", "pennsylvania",
             "rhode island", "south carolina", "south dakota", "tennessee", "texas", "utah",
             "vermont", "virginia", "washington", "west virginia", "wisconsin", "wyoming",
             "district of columbia", "puerto rico", "guam", "virgin islands",
             "northern mariana islands", "american samoa", "federated states of micronesia",
             "marshall islands", "palau"]
US_ABBR = ("al ak az ar ca co ct de fl ga hi id il in ia ks ky la me md ma mi mn ms mo mt ne "
           "nv nh nj nm ny nc nd oh ok or pa ri sc sd tn tx ut vt va wa wv wi wy dc pr gu vi "
           "mp as fm mh pw").split()
COUNTRIES = set()
for c in pycountry.countries:
    for attr in ("name", "common_name"):
        v = getattr(c, attr, None)
        if v and "," not in v and "(" not in v:
            COUNTRIES.add(v.lower())
COUNTRIES |= {"kosovo", "taiwan", "iran", "russia", "syria", "laos", "bolivia", "venezuela",
              "tanzania", "vietnam", "south korea", "north korea", "macao", "macau",
              "western sahara", "réunion", "reunion", "new caledonia", "mayotte",
              "czech republic", "ivory coast", "cape verde", "the netherlands", "uk",
              "usa", "england", "scotland", "wales", "micronesia"}
# state names that are also countries go to whichever the dev data used
COUNTRIES -= {"georgia", "virgin islands"}

POI_SUFFIX = ("park reserve sanctuary forest refuge area monument preserve wilderness "
              "recreation seashore lakeshore memorial historic site wildlife biosphere "
              "conservation garden gardens").split()

TEMP = "hot hotter cold colder warm warmer chilly freezing cool cooler frosty mild temperate".split()
COND = ("snow snowy snowfall snowstorm rain rainy raining rainfall fog foggy hail hailing "
        "storm stormy storms windy wind cloud cloudy clouds overcast sunny sun sunshine "
        "humid humidity drizzle thunderstorm thunderstorms blizzard sleet showers").split()
SPATIAL = ["within walking distance", "in the same area", "within the same area",
           "faraway", "far away", "far", "nearby", "near", "close", "closest",
           "neighboring", "neighbouring", "around", "distant", "in the area"]
REST_TYPE = ["oyster bar", "food truck", "fast food restaurant", "churrascaria restaurant",
             "restaurant", "pub", "bar", "bistro", "brasserie", "pizzeria", "cafeteria",
             "cafe", "café", "diner", "tavern", "taverna", "steakhouse", "gastropub",
             "churrascaria", "trattoria", "osteria", "buffet", "canteen", "tea house",
             "teahouse", "coffeehouse", "food court", "joint", "sushi bar", "wine bar"]
SORT = ["top-rated", "top rated", "highly rated", "highest rated", "best", "popular",
        "most popular", "top"]
FACILITY = ["wifi", "wi-fi", "parking", "smoking room", "smoking area", "indoor", "outdoor",
            "internet", "pool", "terrace", "patio", "wheelchair accessible", "free wifi"]
CUISINE = ["swiss", "goiano", "tsipouro", "mughlai", "italian", "chinese", "mexican",
           "indian", "thai", "japanese", "french", "greek", "spanish", "korean",
           "vietnamese", "american", "turkish", "lebanese", "ethiopian", "brazilian",
           "german", "caribbean", "cajun", "creole", "seafood", "vegetarian", "vegan",
           "sushi", "bbq", "barbecue", "tapas", "persian", "moroccan", "peruvian",
           "filipino", "indonesian", "malaysian", "cuban", "polish", "russian", "irish"]
MUSIC_ITEM = ["song", "songs", "tune", "track", "artist", "album", "record", "single"]
PARTY_WORDS = ["people", "persons", "ppl", "guests", "of us", "adults", "seats", "diners"]

STOP = set("the a an to of in on it you me my your i we for and is be not that this with "
           "at by from or but are was were do does did what s".split())

TRIG_WEATHER = ["weather", "forecast", "temperature", "temperatures", "temps"] + TEMP + COND
TRIG_BOOK = ["book", "reserve", "reservation", "reservations", "table", "seating", "seat",
             "booking", "eat", "dine", "dinner"] + REST_TYPE
TRIG_PLAY_VERB = ["add", "added", "put", "ad", "play", "stick", "insert", "include", "place"]


class RegexParser:
    """parse(text) -> {"intent": str | None, "slots": {name: value}}"""

    def __init__(self, fuzzy=False):
        self.fuzzy = fuzzy
        self.name = "fuzzy_regex" if fuzzy else "strict_regex"
        F = re.IGNORECASE | re.V1
        A = self._alt
        num = rf"(?:\d+(?:\.\d+)?|{A(NUMW, fz=False)}(?:[ -]{A(NUMW, fz=False)})*|a|an)"
        unit = A(UNITS, raw=True)
        self.num = num
        # ---- intent triggers
        self.re_weather = re.compile(rf"\b{A(TRIG_WEATHER)}\b", F)
        self.re_book = re.compile(
            rf"\b(?:{A(['book', 'reserve'])}\b(?=\s+(?:a|an|me|us|the|for|at|seats?|table|spot|reservations?|\w+\s+(?:for|at|in)\b))"
            rf"|{A(['reservation', 'reservations', 'seating', 'booking'])}\b"
            rf"|(?:table|spot|seats?)\s+for\b|\b(?:eat|dine)\s+at\b"
            rf"|{A(REST_TYPE)}\b)", F)
        self.re_play = re.compile(
            rf"\b(?:{A(TRIG_PLAY_VERB)})\b.+?\b(?:to|onto|on|into|in)\b.+"
            rf"|\b{A(['playlist', 'playlists', 'palylist'])}\b", F)
        # ---- time expressions
        dur = rf"{num}\s+(?:and\s+(?:a\s+)?half\s+)?{unit}(?:\s+and\s+(?:{num}\s+{unit}|a\s+half))*"
        date = (rf"(?:{A(MONTHS)})(?:\s+the)?\s+(?:\d{{1,2}}(?:st|nd|rd|th)?|{A(ORD + NUMW, fz=False)}"
                rf"(?:[ -]{A(ORD, fz=False)})?)(?:\s+\d{{4}})?|\d{{1,2}}/\d{{1,2}}/\d{{2,4}}")
        clock = rf"(?:{num}|\d{{1,2}}:\d{{2}})\s*(?:am|pm|a\.m\.|p\.m\.|o\s*clock)"
        self.re_time = re.compile(
            rf"\b(?P<t>{dur}\s+from\s+now|in\s+{dur}|{date}|{clock}"
            rf"|(?:this|next|last)\s+(?:week|weekend|month|year|autumn|fall|winter|spring|summer|season)"
            rf"|{A(['today', 'tonight', 'tomorrow', 'now', 'noon', 'midnight', 'breakfast', 'lunch', 'brunch', 'dinner', 'supper', 'meal', 'this morning', 'this afternoon', 'this evening', 'tomorrow morning', 'tomorrow night'])}"
            rf"|{A(MONTHS)}|{A(DAYS)}|christmas(?:\s+day)?|new year s(?:\s+day)?|thanksgiving)\b", F)
        # ---- shared slot regexes
        self.re_temp = re.compile(rf"\b(?P<v>{A(TEMP)})\b", F)
        self.re_cond = re.compile(rf"\b(?P<v>{A(COND)})\b", F)
        self.re_spatial = re.compile(rf"\b(?P<v>{A(SPATIAL)})\b", F)
        self.re_current = re.compile(r"\b(?P<v>current (?:place|location|position|spot)|here)\b", F)
        self.re_locphrase = re.compile(
            r"\b(?:in|at|for|of|to|near|around|close to|from|nearby)\s+(?P<loc>(?:(?!\b(?:in|at|for|on|to|with|during|that|which|who|is|will|this|next|tonight|today|tomorrow|now|and|or)\b)[\w'\-.é]+\s*)+)", F)
        # ---- BookRestaurant
        self.re_party_num = re.compile(
            rf"\b(?:for|of|seat|seats|accommodate|party of)\s+(?:a\s+party\s+of\s+)?(?P<v>\d+|{A(NUMW, fz=False)})\b(?!\s*(?:am|pm|{unit}|/))", F)
        self.re_party_desc = re.compile(
            r"\b(?:for|with)\s+(?P<v>(?:me|my\s+\w+|[a-z]+(?:\s+[a-z]+){0,3})\s+and\s+(?:i|me|my\s+\w+|[a-z]+(?:\s+[a-z]+)?))(?=\s+(?:at|in|to|for|on)\b|$)"
            r"|^(?P<v>my\s+\w+\s+and\s+i)\b", F)
        self.re_rtype = re.compile(rf"\b(?P<v>{A(REST_TYPE)})\b", F)
        self.re_sort = re.compile(rf"\b(?P<v>{A(SORT)})\b", F)
        self.re_facility = re.compile(rf"\b(?P<v>{A(FACILITY)})\b", F)
        self.re_cuisine = re.compile(rf"\b(?P<v>{A(CUISINE)})\b(?=\s+(?:food|restaurant|place|cuisine|bistro|cafe|pub|bar|diner)|\s*$)", F)
        self.re_dish = re.compile(
            r"\b(?:serves?|serving|that has|has|with)\s+(?P<v>(?:(?!\b(?:in|at|for|on|near|nearby|close|within|food)\b)[\w'\-é]+\s*)+)", F)
        self.re_rname = re.compile(
            r"\b(?:at|book|to)\s+(?P<v>(?:the\s+)?(?:(?!\b(?:in|for|on|at|close|near|nearby|with|that|a|an|me|us|reservation|reservations|table|spot|seat|seats|restaurant|place)\b)[\w'\-é&]+\s*)+?)(?=\s+(?:in|for|on|close|near|nearby)\b|\s*$)", F)
        self.re_poi = re.compile(
            rf"\b(?:close to|near|nearby|around|within the same area as|in the same area as|downtown|walking distance of|far from)\s+(?P<v>(?:(?!\b(?:in|for|on|at|that|which|this|next)\b)[\w'\-.é]+\s*)+)", F)
        # ---- AddToPlaylist
        verbs = A(TRIG_PLAY_VERB)
        self.re_add = re.compile(
            rf"\b(?:{verbs})\s+(?P<item>.+?)\s+(?:to|onto|on|into|in)\s+(?P<target>.+?)\s*[.!?]*$", F)
        self.re_add_greedy = re.compile(
            rf"\b(?:{verbs})\s+(?P<item>.+)\s+(?:to|onto|on|into|in)\s+(?P<target>(?:my|our|the|a)\s+.+?)\s*[.!?]*$", F)
        self.re_add_passive = re.compile(
            rf"\b(?:can|could)\s+(?P<item>this\s+\w+|.+?)\s+(?:get|be)\s+added\s+to\s+(?P<target>.+?)\s*[.!?]*$"
            rf"|\bi\s+want\s+(?P<item>.+?)\s+to\s+go\s+on\s+(?P<target>.+?)\s*[.!?]*$", F)
        self.re_pl_word = A(["playlist", "palylist", "play list", "list"])
        self.re_mitem = re.compile(rf"\b(?P<v>{A(MUSIC_ITEM)})\b", F)

    # build an alternation; in fuzzy mode words of >= 4 letters allow 1 edit
    def _alt(self, words, raw=False, fz=True):
        words = sorted(set(words), key=len, reverse=True)
        if raw:
            return "(?:" + "|".join(words) + ")"
        parts = []
        for w in words:
            e = re.escape(w).replace(r"\ ", r"\s+")
            if self.fuzzy and fz and len(w) >= 4:
                e = f"(?:{e}){{e<=1}}"
            parts.append(e)
        return "(?:" + "|".join(parts) + ")"

    # ------------------------------------------------------------------ parse
    def parse(self, text):
        t = text.strip()
        scores = {
            "AddToPlaylist": 2 * bool(self.re_play.search(t)),
            "BookRestaurant": len(self.re_book.findall(t)),
            "GetWeather": len(self.re_weather.findall(t)),
        }
        # an "add X to Y" frame is decisive; otherwise most trigger hits wins
        if scores["AddToPlaylist"] and (re.search(r"\bplaylist|palylist\b", t, re.I)
                                        or not re.search(r"\b(?:book|reserve|reservations?|table for|forecast|weather)\b", t, re.I)):
            intent = "AddToPlaylist"
        else:
            scores["AddToPlaylist"] = 0
            best = max(scores, key=scores.get)
            intent = best if scores[best] > 0 else None
        if intent is None:
            return {"intent": None, "slots": {}}
        slots = getattr(self, "_slots_" + intent)(t)
        return {"intent": intent, "slots": {k: v.strip(" ,.!?") for k, v in slots.items() if v and v.strip(" ,.!?")}}

    # -------------------------------------------------------- slot helpers
    def _first(self, rx, t, group="v"):
        m = rx.search(t)
        return m.group(group) if m else None

    def _split_location(self, phrase):
        """Split 'mount victory macao' into {city, country}; uses gazetteers."""
        out = {}
        words = phrase.strip(" ,.!?").split()
        if not words:
            return out
        low = [w.lower().strip(",.!?") for w in words]

        def match_tail(names, maxlen=4):
            for n in range(min(maxlen, len(low)), 0, -1):
                cand = " ".join(low[-n:])
                if self._inlist(cand, names):
                    return n
            return 0

        nc, ns = match_tail(COUNTRIES), match_tail(US_STATES)
        if nc and nc > ns:
            out["country"] = " ".join(words[-nc:]); words, low = words[:-nc], low[:-nc]
        n = match_tail(US_STATES) or (1 if low and low[-1] in US_ABBR and (len(low) > 1 or out == {}) else 0)
        if n:
            out["state"] = " ".join(words[-n:]); words, low = words[:-n], low[:-n]
        if words:
            rest = " ".join(words)
            if low[0] in ("the",) and len(low) > 1:
                rest = " ".join(words[1:]); low = low[1:]
            if any(self._inlist(w, POI_SUFFIX) for w in low):
                out["geographic_poi"] = rest
            elif not all(w in STOP for w in low):
                out["city"] = rest
        return out

    def _inlist(self, s, names):
        if not self.fuzzy or len(s) < 5:
            return s in names if isinstance(names, set) else s in set(names)
        if s in names:
            return True
        # 1-edit tolerance on gazetteer entries of similar length
        for n in names:
            if abs(len(n) - len(s)) <= 1 and len(n) >= 5 and re.fullmatch(f"(?:{re.escape(n)}){{e<=1}}", s):
                return True
        return False

    def _remove(self, t, *vals):
        for v in vals:
            if v:
                t = re.sub(r"\b" + re.escape(v) + r"\b", " ", t, count=1, flags=re.I)
        return t

    # ---------------------------------------------------------- GetWeather
    def _slots_GetWeather(self, t):
        s = {}
        s["timeRange"] = self._first(self.re_time, t, "t")
        s["condition_temperature"] = self._first(self.re_temp, t)
        s["condition_description"] = self._first(self.re_cond, t)
        s["spatial_relation"] = self._first(self.re_spatial, t)
        s["current_location"] = self._first(self.re_current, t)
        rest = self._remove(t, s["timeRange"], s["condition_temperature"],
                            s["condition_description"], s["current_location"])
        rest = re.sub(r"\b(?:weather|forecast)\b", " ", rest, flags=re.I)
        best = None
        for m in self.re_locphrase.finditer(rest):
            loc = m.group("loc").strip()
            if loc.lower().split()[0] in STOP and len(loc.split()) == 1:
                continue
            if s["spatial_relation"] and loc.lower() == s["spatial_relation"].lower():
                continue
            best = loc  # last location phrase wins ("... in X")
        if best:
            best = re.sub(r"^(?:the\s+)?(?:area\s+)?(?:neighboring\s+|near\s+)?", "", best, flags=re.I)
            s.update(self._split_location(best))
        return s

    # ------------------------------------------------------ BookRestaurant
    def _slots_BookRestaurant(self, t):
        s = {}
        s["timeRange"] = self._first(self.re_time, t, "t")
        s["party_size_number"] = self._first(self.re_party_num, t)
        s["party_size_description"] = self._first(self.re_party_desc, t)
        s["sort"] = self._first(self.re_sort, t)
        s["facility"] = self._first(self.re_facility, t)
        s["spatial_relation"] = self._first(self.re_spatial, t)
        s["cuisine"] = self._first(self.re_cuisine, t)
        dish = self._first(self.re_dish, t)
        if dish and not (s.get("facility") and s["facility"].lower() in dish.lower()):
            s["served_dish"] = dish
        rt = self.re_rtype.search(t)
        if rt:
            s["restaurant_type"] = rt.group("v")
        poi = self._first(self.re_poi, t)
        if poi:
            loc = self._split_location(poi)
            if "country" in loc or "state" in loc:
                s.update(loc)
            else:
                s["poi"] = poi
        # restaurant name: "at the X" / "book X for" that is not a generic type
        m = self.re_rname.search(self._remove(t, s.get("timeRange"), s.get("party_size_description")))
        if m:
            v = m.group("v").strip()
            vl = v.lower()
            if (vl not in ("the", "a", "an") and not self.re_rtype.fullmatch(vl.replace("the ", ""))
                    and not self._inlist(vl, COUNTRIES) and not self._inlist(vl, US_STATES)
                    and not (s.get("poi") and vl in s["poi"].lower())
                    and not (s.get("party_size_number") and vl == s["party_size_number"].lower())):
                s["restaurant_name"] = v
        # location after "in"
        rest = self._remove(t, s.get("timeRange"), s.get("restaurant_name"), s.get("poi"))
        for m in re.finditer(r"\bin\s+(?:the\s+city\s+of\s+)?(?P<loc>(?:(?!\b(?:in|at|for|on|with|that|which|this|next|close|near|nearby|tonight|today|tomorrow|now)\b)[\w'\-.é]+\s*)+)", rest, re.I):
            loc = m.group("loc").strip()
            if loc.lower() in STOP:
                continue
            for k, v in self._split_location(loc).items():
                s.setdefault(k, v)
        return s

    # ------------------------------------------------------- AddToPlaylist
    def _slots_AddToPlaylist(self, t):
        s = {}
        m = self.re_add_greedy.search(t) or self.re_add.search(t) or self.re_add_passive.search(t)
        if not m:
            m2 = re.search(r"(?:to|onto|on|into)\s+(?P<target>.+?)\s*[.!?]*$", t, re.I)
            target, item = (m2.group("target") if m2 else ""), ""
        else:
            item, target = m.group("item"), m.group("target")
        # ---- target: [my|the] [playlist (called|named)] NAME [playlist]
        tg = target.strip()
        om = re.match(r"(?P<own>my|our)\s+(?:playlist\s+)?(?P<r>.+)$", tg, re.I)
        if om:
            s["playlist_owner"] = om.group("own"); tg = om.group("r")
        else:
            tg = re.sub(r"^the\s+", "", tg, flags=re.I)
        tg = re.sub(rf"^{self.re_pl_word}\s+(?:called\s+|named\s+|titled\s+)?", "", tg, flags=re.I)
        tg = re.sub(rf"\s+{self.re_pl_word}$", "", tg, flags=re.I)
        tg = re.sub(r"\s+my\s+playlist$", "", tg, flags=re.I)
        if re.search(r"\s+my$", tg, re.I):  # "to sxsw latin my playlist"
            s["playlist_owner"] = tg.split()[-1]; tg = " ".join(tg.split()[:-1])
        s["playlist"] = tg
        # ---- item
        it = item.strip()
        it = re.sub(r"^(?:the\s+name|the\s+song|the\s+track)\s+(?=\w+\s+\w+)", "", it, flags=re.I) if not re.match(r"^the\s+(?:song|track|tune|artist|album)$", it, re.I) else it
        mi = re.match(rf"^(?:this|that|the|a|an|another|one)\s+(?P<mi>{self._alt(MUSIC_ITEM)})\b(?:\s+(?:by|from|named|called)?\s*(?P<a>.+))?$", it, re.I)
        if mi:
            s["music_item"] = mi.group("mi")
            if mi.group("a"):
                s["artist"] = mi.group("a")
            return s
        mi = re.match(rf"^(?:(?:this|the|a|an)\s+)?(?P<a>.+?)\s*(?:s\s+)?(?P<mi>{self._alt(MUSIC_ITEM)})$", it, re.I)
        if mi and mi.group("a").lower() not in ("this", "the", "a", "an"):
            s["artist"] = re.sub(r"^(?:this|the|a|an)\s+", "", mi.group("a"), flags=re.I)
            s["music_item"] = mi.group("mi")
            if s["artist"].lower().endswith(" music"):
                s["artist"] = s["artist"][:-6]
                del s["music_item"]
            return s
        mi = re.match(rf"^(?P<mi>{self._alt(MUSIC_ITEM)})\s+(?:by\s+|named\s+|called\s+)?(?P<a>.+)$", it, re.I)
        if mi:
            s["music_item"] = mi.group("mi"); s["artist"] = mi.group("a")
            return s
        mi = re.match(rf"^(?P<mi>{self._alt(MUSIC_ITEM)})$", it, re.I)
        if mi:
            s["music_item"] = mi.group("mi")
            return s
        if re.search(r"\s+music$", it, re.I):
            s["artist"] = it[:-6]
            return s
        words = it.lower().split()
        # names of 2-3 content words read as artists; titles are longer or contain function words
        if 2 <= len(words) <= 3 and not any(w in STOP for w in words):
            s["artist"] = it
        elif words:
            s["entity_name"] = it
        return s


if __name__ == "__main__":
    import json, sys
    p = RegexParser(fuzzy="--fuzzy" in sys.argv)
    for line in sys.stdin:
        print(json.dumps(p.parse(line.strip())))
