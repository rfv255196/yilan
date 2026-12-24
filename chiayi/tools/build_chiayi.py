import sys, json, os, re, html
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8')
tpl_path, places_path, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]
P = json.load(open(places_path, encoding='utf-8'))
T = 'turkey'
TR = ('七面鳥ご飯', 'rice')
# id: (表示名, ジャンル, 価格帯, 価格テキスト, 定番, イラスト, メモ, 出典, 要確認, 採用する検索結果)
R = {
0: ('阿宏師火雞肉飯(光華阿宏火雞肉飯總店)', T, 1, '$', *TR, 'コメントと「七面鳥ご飯めぐり」の表の両方に登場', 'cmt', 0, 0),
1: ('嘉義肉羹專賣店', 'noodle', 1, '$', 'とろみ肉スープ', 'geng', 'コメントによると、今は持ち帰りのみ', 'cmt', 0, 0),
2: ('嘉義黑人涼麵', 'noodle', 1, '$', '冷やし麺', 'dry', '嘉義の冷やし麺は、ごまだれにマヨネーズを合わせるのが特徴', 'cmt', 0, 0),
3: ('阿波鴨肉麵', 'noodle', 1, '$', '鴨肉の汁なし麺', 'dry', '「汁なし麺がおすすめ。たれが甘めでおいしい」。休みはFacebookで告知', 'cmt', 0, 0),
4: ('巴倫司康', 'sweet', 1, '$', 'スコーン', 'bun', '「その場で食べて、生クリームを必ず付ける」。コメントの表記は「巴倫斯康」', 'cmt', 0, 0),
5: ('嘉義品安豆漿豆花', 'sweet', 1, '$', '豆乳豆花', 'redbean', '「豆乳シャーベットとタロ芋団子を足すのがおすすめ」', 'cmt', 0, 0),
6: ('阿娥豆漿豆花', 'sweet', 1, '$', '豆乳豆花', 'redbean', '甘さ控えめが好きな人向け。3人のコメントに登場', 'cmt', 0, 0),
7: ('安南河粉', 'noodle', 1, '$', 'フォー・炒め米麺', 'beef', '「フォーも炒め米麺もおいしい。何を頼んでも当たり」', 'cmt', 0, 0),
8: ('林聰明沙鍋魚頭', 'sea', 2, '$$', '魚の頭の土鍋煮込み', 'fish', '魚の頭が苦手なら野菜の土鍋(沙鍋菜)でよい。七面鳥ご飯も頼める', 'cmt', 0, 0),
9: ('嘉龍牌香腸(嘉龍牌黑香腸)', 'snack', 1, '$', '炭火焼きソーセージ', 'sausage', '1980年創業の炭火焼きソーセージの屋台。もち米の腸詰めもある。「548特製意麵」と同じ店先で、地図のリンクはその店を開く', 'cmt', 1, 0),
10: ('阿玲水餃煎餃', 'dim', 1, '$', '焼き餃子', 'dumpling', 'コメントの表記は「阿玲煎餃」', 'cmt', 0, 0),
11: ('阿吉鱔魚麵', 'noodle', 1, '$', 'タウナギ麺', 'dry', '営業は金・土・日の午後だけ', 'cmt', 0, 0),
12: ('阿美臭豆腐', 'snack', 1, '$', '臭豆腐', 'tofu', '', 'cmt', 0, 0),
13: ('福州傻瓜意麵', 'noodle', 1, '$', '福州式の汁なし麺', 'dry', '「傻瓜乾麵」と呼ばれる、自分でたれを混ぜる汁なし麺', 'cmt', 0, 0),
14: ('余媽媽老麵店(創始店)', 'noodle', 1, '$', '具なしの汁なし麺', 'dry', '推しは「陽春乾麵」(具なしの汁なし麺)。保安分店もある', 'cmt', 0, 0),
15: ('九天宮月眉鴨肉焿', 'noodle', 1, '$', '鴨肉のとろみスープ', 'geng', 'コメントの表記は「月眉鴨肉羹」。嘉義市内から離れた新港鄉にある', 'cmt', 0, 0),
16: ('陳氏姊妹蒸餃', 'dim', 1, '$', '蒸し餃子', 'dumpling', '新港鄉にある', 'cmt', 0, 0),
17: ('山越拉麵', 'noodle', 2, '$$', 'ラーメン', 'soup', '', 'cmt', 0, 0),
18: ('煙拉麵けむり', 'noodle', 2, '$$', 'ラーメン', 'soup', '', 'cmt', 0, 0),
19: ('八谷 豬排 咖哩 民族店', 'meat', 2, '$$', 'とんかつ', 'fried', '2人のコメントに登場。文雅店もある', 'cmt', 0, 0),
20: ('興 烤串 海鮮 鍋燒', 'sea', 2, '$$', '串焼きと海鮮', 'skewer', 'コメントの表記は「興 台式海鮮酒食」。夜だけの居酒屋', 'cmt', 0, 0),
21: ('咱台灣人的冰', 'sweet', 1, '$', 'かき氷', 'ice', '「かき氷のほかに、さつまいもの蜜煮も頼める」', 'cmt', 0, 0),
22: ('金馬肉粥', 'noodle', 1, '$', '肉粥とおかず', 'congee', '「少ないお金でテーブルいっぱい。おかずと揚げ物をたくさん足す」。夜営業', 'cmt', 0, 0),
23: ('崇文錦魯麵', 'noodle', 1, '$', 'とろみあんかけ麺', 'soup', '「にんにくを必ず入れる。魚団子がすごくおいしい」', 'cmt', 0, 0),
24: ('阿溪雞肉飯', T, 1, '$', *TR, '「朝6時から行列。半熟卵と辛味を足す」。表では「アヒルの卵と一緒に」', 'cmt', 0, 0),
25: ('王家祖傳本產牛雜湯', 'meat', 1, '$', '牛もつスープ', 'beef', '東市場の中。コメントの表記は「東市場牛雜湯」', 'cmt', 0, 0),
26: ('國華街煎粿', 'snack', 1, '$', '焼き米粉餅', 'ricecake', '朝だけの店', 'cmt', 0, 0),
27: ('桔吉力早餐', 'cafe', 1, '$', 'フレンチトースト', 'bun', '2人のコメントに登場。「フレンチトーストをそのまま頼む」', 'cmt', 0, 0),
28: ('阿焜早點', 'cafe', 1, '$', '胡椒ネギ餅', 'scallion', '「カリッと音がする歯ごたえ」', 'cmt', 0, 0),
29: ('新港鴨肉羹', 'noodle', 1, '$', '鴨肉のとろみスープ', 'geng', '「鴨肉のとろみスープは新港だけ」「辛味の粉を必ず入れる」。新港鄉の本店', 'cmt', 0, 0),
30: ('嘉義人火雞肉飯', T, 1, '$', *TR, '垂楊路の店。台湾式のカレーライスもある。表では「小皿料理が豊富」', 'cmt', 0, 0),
31: ('豪哥豆花', 'sweet', 1, '$', '豆乳豆花', 'redbean', '', 'cmt', 0, 0),
32: ('LoHa甘丹簡單輕茶飲 嘉義民族店', 'sweet', 1, '$', 'サトウキビ緑茶', 'drink', 'コメントの「甘丹」。市内に複数の店がある', 'cmt', 0, 0),
33: ('朵朵', 'sweet', 1, '$', 'リンゴ緑茶', 'drink', '外に看板がなく、中山路454號の「啾愛手作廚房」の中。電話予約が必要とのコメント', 'cmt', 0, 0),
34: ('韻沏好醇茶專賣 嘉義民權店', 'sweet', 1, '$', 'リンゴ紅茶', 'drink', 'コメントの表記は「韻汔好」。民族店もある', 'cmt', 0, 0),
35: ('大人味 日.印咖喱', 'sea', 2, '$$', 'カレー', 'rice', '「店主が細部までこだわる」。土・日が休み', 'cmt', 0, 0),
36: ('金御咖哩', 'sea', 1, '$', '揚げ鶏もも肉ご飯', 'fried', '「揚げ鶏もも肉ご飯が大好き。カレーはいまいち」', 'cmt', 0, 0),
37: ('貳頭雞炸飲店', 'snack', 1, '$', '甘口フライドチキン', 'fried', '甘口の揚げ鶏が好きな人向け。深夜まで', 'cmt', 0, 0),
38: ('嘉義車頭火雞肉飯', T, 1, '$', *TR, '嘉義駅の向かいで便利', 'cmt', 0, 0),
39: ('桃城三禾火雞肉飯', T, 1, '$', *TR, 'コメントと「七面鳥ご飯めぐり」の表の両方に登場', 'cmt', 0, 0),
40: ('可口火雞肉飯', T, 1, '$', *TR, '', 'cmt', 0, 0),
41: ('檜町火雞肉飯', T, 1, '$', *TR, '', 'cmt', 0, 0),
42: ('這一家火雞肉飯', T, 1, '$', *TR, '', 'cmt', 0, 0),
43: ('榮興茶行', 'sweet', 1, '$', '仙草ゼリー入りのお茶', 'drink', '台林店もある', 'cmt', 0, 0),
44: ('三味果汁', 'sweet', 1, '$', 'フルーツジュース', 'drink', '成仁街50號の店', 'cmt', 0, 0),
45: ('嘉義諸羅山涼麵', 'noodle', 1, '$', '冷やし麺', 'dry', '', 'cmt', 0, 0),
46: ('黃記涼麵涼圓', 'noodle', 1, '$', '冷やし麺', 'dry', '', 'cmt', 0, 0),
47: ('羅家涼麵', 'noodle', 1, '$', '冷やし麺', 'dry', '午前中だけ', 'cmt', 0, 0),
48: ('北回水晶餃', 'dim', 1, '$', '水晶餃子', 'dumpling', '皮が透明な餃子', 'cmt', 0, 0),
49: ('好味道肉包店', 'dim', 1, '$', '水晶餃子', 'dumpling', 'コメントの「好味道」。営業時間は不明', 'cmt', 1, 1),
50: ('桃城豆花 光華路', 'sweet', 1, '$', '豆花', 'redbean', '興業店もある', 'cmt', 0, 0),
51: ('嘉糖水豆花甜品制研所', 'sweet', 1, '$', '豆花', 'redbean', '', 'cmt', 0, 0),
52: ('諸羅山香腸', 'snack', 1, '$', 'ソーセージ', 'sausage', '', 'cmt', 0, 0),
53: ('小江壺生煎包', 'dim', 1, '$', '焼き小籠包', 'xlb', '', 'cmt', 0, 0),
54: ('純情專売所', 'sweet', 1, '$', 'ベビーカステラ', 'bun', '休みはInstagramで告知', 'cmt', 0, 0),
55: ('劉湯圓甜酒釀燒冷冰', 'sweet', 1, '$', '白玉団子', 'redbean', '', 'cmt', 0, 0),
56: ('阿潘肉包 創始-文化店', 'dim', 1, '$', '肉まん', 'bun', '「カレー餃子がおいしい」', 'cmt', 0, 0),
57: ('Liaison栗葉', 'sea', 2, '$$', 'パスタ', 'dry', '営業情報はInstagramで告知', 'cmt', 0, 0),
58: ('崇沐義大利麵餐廳', 'sea', 2, '$$', 'パスタ', 'dry', '先にオンラインで予約', 'cmt', 0, 0),
59: ('久里山廚房 Kurisan', 'sea', 2, '$$', 'パスタ', 'dry', '', 'cmt', 0, 0),
60: ('島上西西', 'cafe', 2, '$$', 'ブランチ', 'crepe', '営業は土・日・月・火', 'cmt', 0, 0),
61: ('hoyohoyo早午餐', 'cafe', 2, '$$', 'ブランチ', 'crepe', '休みはFacebookで告知', 'cmt', 0, 0),
62: ('Archers Kitchen 弓箭手', 'cafe', 2, '$$', 'サンドイッチ', 'bun', '「サンドイッチがすごくおいしい」', 'cmt', 0, 0),
63: ('明明MingMing', 'cafe', 2, '$$', 'コーヒー', 'coffee', '休みはInstagram・Facebookで告知', 'cmt', 0, 0),
64: ('荏苒咖啡', 'cafe', 2, '$$', 'コーヒー', 'coffee', '', 'cmt', 0, 0),
65: ('花居咖啡 HUA COFFEE', 'cafe', 2, '$$', 'バスクチーズケーキ', 'coffee', '「バスクチーズケーキがおいしい」', 'cmt', 0, 0),
66: ('肉嘞忠義總店', 'meat', 2, '200〜400元', '肉の丼', 'rice', 'コメントのGoogleマップ画面から。店内なら味噌汁がおかわり無料', 'cmt', 0, 0),
67: ('國王的菜 印度餐廳', 'sea', 2, '400〜600元', 'インドカレーとナン', 'soup', 'コメントのGoogleマップ画面と料理写真から。店の裏が線路', 'cmt', 0, 0),
68: ('桃城南門 雞肉飯(安和總店)', T, 1, '$', *TR, '表では「豚足も頼める」', 'tur', 0, 0),
69: ('郭家雞肉飯', T, 1, '$', *TR, '表では「もち米の腸詰めも頼める」。未明4時まで', 'tur', 0, 0),
70: ('劉里長火雞肉飯', T, 1, '$', *TR, '表では「スペアリブがおいしい」', 'tur', 0, 0),
71: ('大同火雞肉飯', T, 1, '$', *TR, '表では「小皿料理が多い」', 'tur', 0, 0),
72: ('和平嘉義火雞肉飯', T, 1, '$', *TR, '', 'tur', 0, 0),
73: ('嘉義阿麗雞肉飯總店', T, 1, '$', *TR, '', 'tur', 0, 0),
74: ('嘉義公園火雞肉飯', T, 1, '$', *TR, '表では新生路。Googleマップでは忠孝路の店が出た', 'tur', 1, 0),
75: ('博愛雞肉飯', T, 1, '$', *TR, '', 'tur', 0, 0),
76: ('阿明火雞肉飯', T, 1, '$', *TR, '表では延平街。Googleマップでは吳鳳北路の店が出た', 'tur', 1, 0),
77: ('蕭老師火雞肉飯', T, 1, '$', *TR, '', 'tur', 0, 0),
78: ('東門雞肉飯 和平店', T, 1, '$', *TR, '朝5時から', 'tur', 0, 0),
79: ('呆獅雞肉飯', T, 1, '$', *TR, '', 'tur', 0, 0),
80: ('民主火雞肉飯', T, 1, '$', *TR, '', 'tur', 0, 0),
81: ('簡單火雞肉飯', T, 1, '$', *TR, '', 'tur', 0, 0),
82: ('阿霞火雞肉飯 創始店', T, 1, '$', *TR, '二代店(中正路)もある', 'tur', 0, 0),
83: ('阿樓師火雞肉飯', T, 1, '$', *TR, '夕方から深夜まで', 'tur', 0, 0),
84: ('阿信美食', T, 1, '$', *TR, '表では「阿信火雞肉飯」。夜9時40分から未明まで', 'tur', 1, 0),
}
HR_OVERRIDE = {9: '不明(同じ店先の548特製意麵は11:00–22:00／木休)', 52: '15:00–21:30／無休', 5: '11:00–22:00(日10:00〜)／無休'}
ZH, JA = '一二三四五六日', '月火水木金土日'
def hours(h):
    if not h or len(h) < 7: return '不明'
    v = [h.get(d, '?') for d in ZH]
    op = [x for x in v if x != '休息']
    if not op: return '不明'
    base = Counter(op).most_common(1)[0][0]
    closed = ''.join(JA[i] for i, x in enumerate(v) if x == '休息')
    other = {}
    for i, x in enumerate(v):
        if x not in ('休息', base): other.setdefault(x, []).append(JA[i])
    s = base
    if other: s += '(' + '、'.join(''.join(ds) + ' ' + x for x, ds in other.items()) + ')'
    return s + '／' + ('・'.join(closed) + '休' if closed else '無休')
D = []
for i in range(85):
    name, g, tier, price, dish, ic, note, src, unc, pick = R[i]
    r = P[str(i)]['rs'][pick] if pick is not None else None
    ad = (r or {}).get('ad') or ''
    area = '嘉義市東區' if '東區' in ad else '嘉義市西區' if '西區' in ad else '新港鄉' if '新港鄉' in ad else '不明'
    D.append(dict(id=i, name=name, area=area, g=g, tier=tier, price=price, note=note, src=src,
                  lat=r and round(r['la'], 6), lng=r and round(r['lo'], 6), pid=(r or {}).get('pid') or '', unc=bool(unc),
                  dish=dish, ic=ic, hr=HR_OVERRIDE.get(i) or (hours(r.get('hr')) if r else '不明'), gname=(r or {}).get('n') or ''))
t = open(tpl_path, encoding='utf-8').read()
css_a = t.index('<style>\n.top{'); css_b = t.index('<section class="band top">')
css1 = t[css_a:css_b].replace('.mapbox iframe{', '.mapbox svg,.mapbox iframe{').replace('</style>', '.gmap[hidden]{display:none}.mapbox{aspect-ratio:4/3;max-height:none}@media(max-width:820px){.mapbox{aspect-ratio:4/3}}\n</style>')
css2_a = t.index('<style>\n#filters'); css2_b = t.index('<section class="band">')
css2 = t[css2_a:css2_b]
head = t[:t.index('<body>') + 7]
head = head.replace('<title>宜蘭グルメ地図</title>', '<title>嘉義グルメ地図</title>')
head = re.sub(r'<meta name="claude:search"[^\n]*\n', '', head)
head = head.replace('蘭陽平野の観光案内図に、屋台の赤いスタンプを押していく', '嘉義の街なかの食べ歩き帳').replace('海岸線と蘭陽溪を描いた略地図に、ジャンル色の丸印', '店の位置をジャンル色の丸印で打った略図').replace('宜蘭の田んぼの緑を地', '田んぼの緑を地')
ic_a = t.index("const RIM='#2f5d8c'"); ic_b = t.index('const PH=')
IC = t[ic_a:ic_b]
n_tur = sum(1 for d in D if d['g'] == T)
body = f'''
{css1}<section class="band top">
  <div class="lead">
    <h1>嘉義、<span>何を食べる？</span></h1>
    <p>Threadsの投稿「去嘉義要住在哪裡呀，嘉義有什麼好吃的」のコメント欄で、地元の人たちが勧めていた店を一枚にまとめました。丸印かカードを押すと、その店をハイライトします。</p>
    <div class="stats" id="stats"></div>
    <a class="gmap" id="allmap" href="#" target="_blank" rel="noopener" hidden>Googleマップで全店を見る</a>
    <div id="filters"></div>
  </div>
  <div class="mapbox" id="mapbox">
    <svg id="map" role="img" aria-label="嘉義市内の略図と店の位置"></svg>
    <div class="tip" id="tip"></div>
    <div class="attr" id="attr">店の位置・営業時間: Google Maps(2026年12月時点)／地図は略図。新港鄉の3店は地図の外</div>
  </div>
</section>

{css2}<section class="band">
  <div class="listhead"><h2 id="count">お店一覧</h2><input class="search" id="q" type="search" placeholder="店名・料理で探す(例：豆花)" aria-label="店名・料理で探す"></div>
  <div class="grid" id="grid"></div>
  <p class="foot">料理の絵は定番メニューをイメージしたイラストで、実際の盛り付けとは違います。<code>img</code> フォルダに <code>p番号.jpg</code> の写真を入れると、その店は写真に切り替わります。<br>価格帯はコメントや店の種類から見た目安で、「$」は1人200元くらいまで、「$$」は200〜600元くらいの店です。1元≒約4.8円です。<br>「店名要確認」の印は、コメントの店名・場所とGoogleマップで見つかった店が完全には一致しないものです。行く前にGoogleマップで確かめてください。<br>「七面鳥ご飯めぐりの表」は、コメントに貼られていた画像「正宗嘉義一日半遊 不休息吃狂行程」(綠豆嘉義人 作)に載っていた店です。<br>出典：Threads @zeke_6973 の投稿のコメント(qqiechup、y.ty.00、___ypyp___、table_for_duo、ocean_and_moutain、lei.lei182、w840410j、gemini_134340_grace ほか)。</p>
</section>

<script>
{{
const MYMAP=''; // GoogleマイマップのIDを入れると、略図の代わりにマイマップを埋め込む(共有を「リンクを知っている全員」にしておくこと)
const G={{
 turkey:{{n:'七面鳥ご飯',c:'#c8322a'}},
 noodle:{{n:'麺・粥・スープ',c:'#e07a1f'}},
 dim:{{n:'餃子・包子',c:'#b8900b'}},
 snack:{{n:'屋台おやつ・軽食',c:'#7a5230'}},
 meat:{{n:'肉料理',c:'#8a3b6b'}},
 sea:{{n:'料理店・洋食・カレー',c:'#1f6f8b'}},
 sweet:{{n:'デザート・ドリンク',c:'#d4507a'}},
 cafe:{{n:'カフェ・朝ごはん',c:'#2f8a4e'}}
}};
const S={{cmt:'コメントのおすすめ',tur:'七面鳥ご飯めぐりの表'}};
const D={json.dumps([{k: v for k, v in d.items() if k != 'gname'} for d in D], ensure_ascii=False, separators=(',', ':')).replace('}},{{', '}},\n{{').replace('},{', '},\n{')};
{IC}window.__ill=(el,ic)=>{{const w=document.createElement('div');w.innerHTML=`<svg viewBox="0 0 160 100" aria-hidden="true">${{(IC[ic]||IC.dry)()}}</svg>`;el.replaceWith(w.firstChild)}};
const esc=s=>String(s).replace(/[&<>"']/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
// 写真は img/p{{id}}.jpg。ファイルがなければイラストに切り替わる
const pic=d=>`<img src="img/p${{d.id}}.jpg" alt="${{esc(d.name)}}の${{esc(d.dish)}}" loading="lazy" width="640" height="400" onerror="__ill(this,'${{d.ic}}')">`;
const AREAS=['嘉義市東區','嘉義市西區','新港鄉','不明'];
const st={{area:'all',g:'all',src:'all',tier:'all',q:'',sel:null}};
try{{const v=JSON.parse(localStorage.getItem('chiayif')||'null');if(v)Object.assign(st,v,{{sel:null,q:''}})}}catch(e){{}}
const save=()=>{{try{{localStorage.setItem('chiayif',JSON.stringify({{area:st.area,g:st.g,src:st.src,tier:st.tier}}))}}catch(e){{}}}};
const vis=d=>(st.area==='all'||d.area===st.area)&&(st.g==='all'||d.g===st.g)&&(st.src==='all'||d.src===st.src)&&(st.tier==='all'||d.tier==st.tier)&&(!st.q||(d.name+d.dish+d.note+d.price+G[d.g].n).toLowerCase().includes(st.q.toLowerCase()));
document.getElementById('stats').innerHTML=`<span><b>${{D.length}}</b>店</span><span><b>${{D.filter(d=>d.g==='turkey').length}}</b>七面鳥ご飯の店</span><span><b>${{new Set(D.filter(d=>d.area!=='不明').map(d=>d.area)).size}}</b>エリア</span>`;
const row=(lab,key,opts)=>`<div class="frow" role="group" aria-label="${{lab}}"><span>${{lab}}</span>${{opts.map(([v,t,c])=>`<button class="chip" data-k="${{key}}" data-v="${{v}}" aria-pressed="${{st[key]==v}}">${{c?`<i style="background:${{c}}"></i>`:''}}${{esc(t)}}</button>`).join('')}}</div>`;
const fil=document.getElementById('filters');
const drawF=()=>{{fil.innerHTML=row('エリア','area',[['all','すべて'],...AREAS.filter(a=>D.some(d=>d.area===a)).map(a=>[a,a])])+row('ジャンル','g',[['all','すべて'],...Object.entries(G).map(([k,o])=>[k,o.n,o.c])])+row('価格','tier',[['all','すべて'],['1','$ 〜200元'],['2','$$ 200〜600元']])+row('出典','src',[['all','すべて'],...Object.entries(S)])}};
fil.addEventListener('click',e=>{{const b=e.target.closest('.chip');if(!b)return;st[b.dataset.k]=b.dataset.v;save();drawF();render()}});
// map
const svg=document.getElementById('map'),box=document.getElementById('mapbox'),tip=document.getElementById('tip');
const inB=d=>d.lat&&d.area!=='新港鄉';
const C=D.filter(inB),B={{w:Math.min(...C.map(d=>d.lng))-.003,e:Math.max(...C.map(d=>d.lng))+.003,s:Math.min(...C.map(d=>d.lat))-.003,n:Math.max(...C.map(d=>d.lat))+.003}};
const LBL=[['嘉義駅',23.4791,120.4405],['中央噴水池',23.4803,120.4493],['東市場',23.4800,120.4555],['嘉義公園',23.4835,120.4700],['北門駅',23.4880,120.4550],['文化路',23.4855,120.4478],['垂楊路',23.4722,120.4500]];
let drawM=()=>{{}};
if(MYMAP){{
 box.innerHTML=`<iframe src="https://www.google.com/maps/d/embed?mid=${{MYMAP}}" title="嘉義グルメ地図(Googleマイマップ)" allowfullscreen referrerpolicy="no-referrer-when-downgrade"></iframe>`;
 const a=document.getElementById('allmap');a.href='https://www.google.com/maps/d/viewer?mid='+MYMAP;a.hidden=false;
}}else{{
 drawM=()=>{{const W=box.clientWidth,H=box.clientHeight,cf=0.917;
  const k=Math.min(W/((B.e-B.w)*cf),H/(B.n-B.s)),ox=(W-(B.e-B.w)*cf*k)/2,oy=(H-(B.n-B.s)*k)/2;
  const P=(la,lo)=>[ox+(lo-B.w)*cf*k,oy+(B.n-la)*k];
  const small=W<520;
  svg.setAttribute('viewBox',`0 0 ${{W}} ${{H}}`);
  svg.innerHTML=`<rect width="${{W}}" height="${{H}}" fill="var(--land)"/>
  ${{LBL.map(([t,la,lo])=>{{const[x,y]=P(la,lo);return `<text x="${{x}}" y="${{y}}" font-size="${{small?11:13}}" font-weight="700" fill="var(--mut)" text-anchor="middle" opacity=".75">${{t}}</text>`}}).join('')}}
  ${{D.filter(inB).map(d=>{{const[x,y]=P(d.lat,d.lng);return `<circle class="dot${{vis(d)?'':' off'}}${{st.sel===d.id?' on':''}}" data-id="${{d.id}}" cx="${{x.toFixed(1)}}" cy="${{y.toFixed(1)}}" r="${{st.sel===d.id?9:small?4.5:6}}" fill="${{G[d.g].c}}" stroke="var(--bg)" stroke-width="1.5"><title>${{esc(d.name)}}</title></circle>`}}).join('')}}`;
 }};
 new ResizeObserver(()=>drawM()).observe(box);
 svg.addEventListener('mousemove',e=>{{const c=e.target.closest('.dot');if(!c){{tip.style.display='none';return}}const d=D[+c.dataset.id],r=box.getBoundingClientRect();tip.textContent=`${{d.name}}・${{d.dish}}`;tip.style.display='block';const x=e.clientX-r.left+12,y=e.clientY-r.top+12;tip.style.left=Math.max(4,Math.min(x,r.width-tip.offsetWidth-8))+'px';tip.style.top=Math.min(y,r.height-40)+'px'}});
 svg.addEventListener('mouseleave',()=>tip.style.display='none');
 svg.addEventListener('click',e=>{{const c=e.target.closest('.dot');if(!c)return;select(+c.dataset.id,true)}});
}}
// list
const grid=document.getElementById('grid'),cnt=document.getElementById('count');
const gm=d=>d.pid?`https://www.google.com/maps/search/?api=1&query=${{encodeURIComponent(d.name.replace(/\\(.*\\)/,''))}}&query_place_id=${{d.pid}}`:'';
const render=()=>{{const v=D.filter(vis);cnt.textContent=`お店一覧(${{v.length}}店)`;
 grid.innerHTML=v.length?v.map(d=>`<article class="card${{st.sel===d.id?' on':''}}" tabindex="0" data-id="${{d.id}}" id="c${{d.id}}">
 <figure class="pic" style="--t:${{G[d.g].c}}">${{pic(d)}}<figcaption>定番：${{esc(d.dish)}}</figcaption></figure>
 <h3>${{esc(d.name)}}</h3>
 <div class="tags"><span class="tag g" style="background:${{G[d.g].c}}">${{G[d.g].n}}</span><span class="tag">${{esc(d.area)}}</span><span class="price">${{esc(d.price)}}</span></div>
 <p class="hr"><span aria-hidden="true">◷</span> ${{esc(d.hr)}}</p>
 ${{d.note?`<p class="note">${{esc(d.note)}}</p>`:''}}
 <span class="src">${{S[d.src]}}</span>${{d.unc?'<span class="warn">店名要確認</span>':''}}
 ${{d.pid?`<a href="${{gm(d)}}" target="_blank" rel="noopener">Googleマップで開く</a>`:''}}</article>`).join(''):'<p class="empty">条件に合う店がありません。絞り込みを「すべて」に戻してください。</p>';
 drawM()}};
const select=(id,scroll)=>{{st.sel=st.sel===id?null:id;render();if(scroll&&st.sel!==null){{const el=document.getElementById('c'+id);el&&el.scrollIntoView({{behavior:'smooth',block:'center'}})}}}};
grid.addEventListener('click',e=>{{if(e.target.closest('a'))return;const c=e.target.closest('.card');if(c)select(+c.dataset.id,false)}});
grid.addEventListener('keydown',e=>{{if(e.key!=='Enter'&&e.key!==' ')return;const c=e.target.closest('.card');if(c&&e.target===c){{e.preventDefault();select(+c.dataset.id,false)}}}});
document.getElementById('q').addEventListener('input',e=>{{st.q=e.target.value.trim();render()}});
drawF();render();
}}
</script>
</body>
</html>
'''
os.makedirs(os.path.join(out_dir, 'img'), exist_ok=True)
open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8', newline='\n').write(head + body)
# 写真ファイル名一覧
with open(os.path.join(out_dir, 'img', '写真ファイル名一覧.txt'), 'w', encoding='utf-8-sig', newline='\r\n') as f:
    f.write('写真のファイル名と店の対応(このフォルダに入れる。横640×縦400くらいの横長JPEGがおすすめ)\n写真がない店はイラストで表示される\n\n')
    for d in D: f.write(f'p{d["id"]}.jpg\t{d["name"]}\n')
# KML(Googleマイマップ取り込み用)
GN = {'turkey': '七面鳥ご飯', 'noodle': '麺・粥・スープ', 'dim': '餃子・包子', 'snack': '屋台おやつ・軽食', 'meat': '肉料理', 'sea': '料理店・洋食・カレー', 'sweet': 'デザート・ドリンク', 'cafe': 'カフェ・朝ごはん'}
SN = {'cmt': 'コメントのおすすめ', 'tur': '七面鳥ご飯めぐりの表'}
x = html.escape
k = ['<?xml version="1.0" encoding="UTF-8"?>', '<kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>嘉義グルメ地図</name>']
for g, gn in GN.items():
    k.append(f'<Folder><name>{x(gn)}</name>')
    for d in D:
        if d['g'] != g or not d['lat']: continue
        desc = f'定番：{d["dish"]}／エリア：{d["area"]}／価格：{d["price"]}／営業時間：{d["hr"]}' + (f'／メモ：{d["note"]}' if d['note'] else '') + f'／出典：{SN[d["src"]]}'
        k.append(f'<Placemark><name>{x(d["name"])}</name><description>{x(desc)}</description><Point><coordinates>{d["lng"]},{d["lat"]},0</coordinates></Point></Placemark>')
    k.append('</Folder>')
k.append('</Document></kml>')
open(os.path.join(out_dir, 'chiayi_food_map.kml'), 'w', encoding='utf-8', newline='\n').write('\n'.join(k))
print('shops', len(D), 'located', sum(1 for d in D if d['lat']), 'turkey', n_tur, 'areas', Counter(d['area'] for d in D))
out = [d for d in D if d['lat'] and not (23.4530 < d['lat'] < 23.4995 and 120.4315 < d['lng'] < 120.4915)]
print('outside map:', [(d['id'], d['name'], d['lat'], d['lng']) for d in out])
for d in D: print(d['id'], d['name'], '|', d['gname'], '|', d['hr'])
