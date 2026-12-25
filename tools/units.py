"""曲 → ユニットの判定。

shinycolors.wiki の曲ページ冒頭の説明文（"… is a song sung by …"）に出てくるユニット名・アイドル名から決める。
- ユニット名（またはそのメンバーだけ）なら、そのユニット
- 全アイドル参加（{{SCSongUnit|N}}）や10人以上の曲は「全体曲」
- 複数ユニットにまたがる曲は「ユニット横断」
- 判定できない曲は UNIT_OVERRIDES で手当てし、それでも決まらなければ「その他」
"""
import re

# (id, 表示名, wikiでの英語名, メンバー)。並び順がそのまま画面の表示順になる
UNITS = [
    ("illumination", "イルミネーションスターズ", "illumination STARS",
     ["Mano Sakuragi", "Hiori Kazano", "Meguru Hachimiya"]),
    ("alstroemeria", "アルストロメリア", "ALSTROEMERIA",
     ["Amana Osaki", "Tenka Osaki", "Chiyuki Kuwayama"]),
    ("houkago", "放課後クライマックスガールズ", "Houkago Climax Girls",
     ["Kaho Komiya", "Chiyoko Sonoda", "Juri Saijo", "Rinze Morino", "Natsuha Arisugawa"]),
    ("antica", "アンティーカ", "L'Antica",
     ["Mamimi Tanaka", "Yuika Mitsumine", "Sakuya Shirase", "Kiriko Yukoku", "Kogane Tsukioka"]),
    ("noctchill", "ノクチル", "noctchill",
     ["Toru Asakura", "Madoka Higuchi", "Koito Fukumaru", "Hinana Ichikawa"]),
    ("straylight", "ストレイライト", "Straylight",
     ["Fuyuko Mayuzumi", "Mei Izumi", "Asahi Serizawa"]),
    ("shhis", "SHHis", "SHHis", ["Nichika Nanakusa", "Mikoto Aketa"]),
    ("cometik", "CoMETIK", "CoMETIK", ["Luca Ikaruga", "Hana Suzuki", "Haruki Ikuta"]),
]
# PJ: REFRAC7IONS（シャニソン発、既存ユニットを横断して組んだ7ユニット）。(id, 表示名, wikiでの表記, 手で割り当てる曲)
# wiki の説明文に REFRAC7IONS のユニット名（"sung by ''Fumage''" 等）があればそのユニットにする。
# wiki に曲ページがない曲だけ手で割り当てる（所属は "Still blue" の公式セットリスト画像の表記による）。
# アレンジカバーは元の曲のユニットのまま
REFRAC_UNITS = [
    ("cutiefinder", "I'm a Cutie Finder", "I'm a Cutie Finder", []),
    ("fumage", "Fumage", "Fumage", ["AnsokuKaku45°"]),
    ("sonicheart", "Sonic Heart (and Signal)", "Sonic Heart", []),
    ("sigmadesire", "Σ Desire", "Σ Desire", []),
    ("futaritraveler", "ザ・ふたりトラベラー", "FutariTraveler", []),
    ("higanryu", "彼岸流", "Higanryu", []),
    ("no1feelalone", "No 1 feel alone", "No 1 feel alone", []),
]
_REFRAC = [(uid, re.compile(re.escape(wiki), re.I)) for uid, _, wiki, _ in REFRAC_UNITS]
# ユニットに収まらない曲の区分（UNITS・REFRAC_UNITS の後ろに並ぶ）
ALL_ID, CROSS_ID, OTHER_ID = "all", "cross", "other"
EXTRA = [(ALL_ID, "全体曲"), (CROSS_ID, "ユニット横断"), (OTHER_ID, "その他")]

ALL_IDOLS_MIN = 10   # これ以上の人数の曲は全体曲として扱う

IDOL_UNIT = {idol: uid for uid, _, _, members in UNITS for idol in members}
_UNIT_NAMES = {wiki.lower(): uid for uid, _, wiki, _ in UNITS}
_TOKEN = re.compile("|".join(re.escape(n) for n in sorted([*_UNIT_NAMES, *(i.lower() for i in IDOL_UNIT)],
                                                          key=len, reverse=True)), re.I)
_IDOL_LOWER = {i.lower(): i for i in IDOL_UNIT}

# 曲名（表示名）→ ユニットID。wiki から判定できない曲だけ手で補う
UNIT_OVERRIDES = {
    # Shiny PR Offer の PR 曲。説明文にアイドル名がないが、ページ内の担当アイドルは複数ユニットにまたがる
    "GOTCHA": CROSS_ID,          # 芹沢あさひ・八宮めぐる・西城樹里
    "ONE STAR": CROSS_ID,        # 小宮果穂・黛冬優子・和泉愛依
    "輝きにかわる": CROSS_ID,    # 大崎甘奈・市川雛菜・田中摩美々
    # アイドルマスターシリーズ共通のテーマ曲・イメージ曲。出演者は特定のユニットに限らない
    "VOY@GER": ALL_ID,
    "なんどでも笑おう": ALL_ID,
    "GR@TITUDE": ALL_ID,
    # 大感謝祭の曲。チーム曲は他と同じく「ユニット横断」、3チームのメドレーは全体曲
    "永遠色アーチ": CROSS_ID,      # Team.Sol（人数が多く全体曲の閾値に掛かるため手で揃える）
    "感謝のコントレイル": ALL_ID,
    # ミュージカル『騎士団のヴェール』のキャラクターソング。歌唱者はアンティーカのメンバー
    "メモワール・アンタクト": "antica",      # 幽谷霧子
    "月影のアンシェネ": "antica",            # 田中摩美々
    "Once Upon a Secret": "antica",          # 三峰結華
    # wiki に曲ページがない（または別曲のページと混ざっている）
    "Here for you": "noctchill",   # 福丸小糸の曲（wiki の Here for you ページ）
    "283体操": OTHER_ID,
    "シャイニーエクササイズ": OTHER_ID,
    "想像のつばさ": OTHER_ID,
    "ホムラインビテーション": OTHER_ID,   # ページに歌唱者の記載がない
    # AXE8 の放課後クライマックスガールズの曲。wiki の歌唱者は illumination STARS と誤記（2026-12-20 時点）
    "After the glory days": "houkago",
    # デュエプレとのコラボ曲。wiki に曲ページがない
    "放っておかないファイヴァーズ": "houkago",
    # PJ: REFRAC7IONS の曲
    **{song: uid for uid, _, _, songs in REFRAC_UNITS for song in songs},
}


def unit_of_sentence(sentence):
    """wiki の説明文からユニットIDを決める。決められなければ None。"""
    if "SCSongUnit" in sentence:
        return ALL_ID
    for uid, rx in _REFRAC:   # REFRAC7IONS の曲は元ユニットのアイドル名も並ぶので先に見る
        if rx.search(sentence):
            return uid
    units, idols = set(), set()
    for m in _TOKEN.finditer(sentence):
        tok = m.group(0).lower()
        if tok in _UNIT_NAMES:
            units.add(_UNIT_NAMES[tok])
        else:
            idols.add(_IDOL_LOWER[tok])
            units.add(IDOL_UNIT[_IDOL_LOWER[tok]])
    if len(idols) >= ALL_IDOLS_MIN:
        return ALL_ID
    if len(units) == 1:
        return next(iter(units))
    if len(units) > 1:
        return CROSS_ID
    return None


def unit_list():
    return [{"id": uid, "name": name} for uid, name, _, _ in UNITS] + \
           [{"id": uid, "name": name} for uid, name, _, _ in REFRAC_UNITS] + \
           [{"id": uid, "name": name} for uid, name in EXTRA]


# ---------------------------------------------------------------- 公演ごとの歌唱者
# アイドル名 → 担当キャスト（演者がキャスト名だけで書かれている公演で使う）。並びはユニット順
CAST = {
    "櫻木真乃": ["関根瞳"], "風野灯織": ["近藤玲奈"], "八宮めぐる": ["峯田茉優"],
    "大崎甘奈": ["黒木ほの香"], "大崎甜花": ["前川涼子"], "桑山千雪": ["芝崎典子"],
    "小宮果穂": ["河野ひより"], "園田智代子": ["白石晴香"], "西城樹里": ["永井真里子"],
    "杜野凛世": ["丸岡和佳奈"], "有栖川夏葉": ["涼本あきほ"],
    "月岡恋鐘": ["礒部花凜"], "田中摩美々": ["菅沼千紗"], "白瀬咲耶": ["八巻アンナ"],
    "三峰結華": ["希水しお", "成海瑠奈"], "幽谷霧子": ["結名美月"],   # 三峰結華は途中で交代
    "浅倉透": ["和久井優"], "樋口円香": ["土屋李央"], "福丸小糸": ["田嶌紗蘭"], "市川雛菜": ["岡咲美保"],
    "芹沢あさひ": ["田中有紀"], "黛冬優子": ["幸村恵理"], "和泉愛依": ["北原沙弥香"],
    "七草にちか": ["紫月杏朱彩"], "緋田美琴": ["山根綺"],
    "斑鳩ルカ": ["川口莉奈"], "鈴木羽那": ["三川華月"], "郁田はるき": ["小澤麗那"],
}
_IDOL_OF_CAST = {c: idol for idol, casts in CAST.items() for c in casts}
_order = iter(CAST)
UNIT_IDOLS = {name: [next(_order) for _ in members]
              for uid in ("illumination", "alstroemeria", "houkago", "antica", "noctchill",
                          "straylight", "shhis", "cometik")
              for u, name, _, members in UNITS if u == uid}
EVERYONE = "シャイニーカラーズ"   # 出演者全員で歌った曲の表示名（imasdb の表記は「全員」）
_GROUPS = {n: n for n in [*UNIT_IDOLS, *(n for _, n, _, _ in REFRAC_UNITS),
                          "Team.Stella", "Team.Luna", "Team.Sol", "ALEV-1", "デビ太郎",
                          "ナイトウィッチ", "ポップゾンビ", "スイートアニマル", "ジョイフルデビル"]}
_GROUPS |= {"シーズ": "SHHis", "コメティック": "CoMETIK"}


def performer_names(text):
    """imasdb の演者の表記 → (アイドル名・ユニット名のリスト, 解釈できなかった語のリスト)。"""
    text = re.sub(r"\s*\((?:※|\*\d+)\)", "", text)                                      # 注記の印
    text = re.sub(r"\s*\((?:[^():]*・)?(?:コーラス|バックダンス|演劇パート参加)[^():]*:(?:[^()]|\([^()]*\))*\)", "", text)
    text = re.sub(r"([^\s(),]+)\(([^()]+)\)", lambda m: m[1] if m[1] in CAST else m[0], text)  # アイドル(キャスト)
    if text.startswith("全員"):                                                       # 全員 (○○を含む)
        return [EVERYONE], []
    text = re.sub(r"([^\s(),]+) \(([^()]+)\)", lambda m: m[2] if m[1] in _GROUPS else m[0], text)  # ユニット (歌ったメンバー)
    names, unknown = [], []
    for tok in re.split(r"\s*(?:,|×|/|\bwith\b|アンサンブル:)\s*", text):
        if not tok or tok == "会場のプロデューサー":
            continue
        name = tok if tok in CAST else _IDOL_OF_CAST.get(tok) or _GROUPS.get(tok)
        (names if name else unknown).append(name or tok)
    return tidy_performers(names), unknown


def tidy_performers(names):
    """重複を除き、ユニットの全員がそろっていればユニット名にまとめる。"""
    names = list(dict.fromkeys(names))
    if EVERYONE in names:
        return [EVERYONE]
    for unit, idols in UNIT_IDOLS.items():
        if unit in names or (set(idols) == set(names)):
            names = [n for n in names if n not in idols]
            if unit not in names:
                names.append(unit)
    return names
