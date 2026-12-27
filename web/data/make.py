#!/usr/bin/env python3
"""髮型書與髮色資料：改這裡 → python3 web/data/make.py → web/data/hairstyles.json
名稱與流行出處都來自 SRC 的文章；尺寸、分鐘、週數是一般建議值，App 內會標示。"""
import json, os, re
from collections import Counter
here = os.path.dirname(os.path.abspath(__file__)); DAY = '2026-12-27'
SRC = {
 'b727': ['女人我最大／美人圈', 'https://www.beauty321.com/amp/post/72727', '2026-07-08'], 'b720': ['女人我最大／美人圈', 'https://www.beauty321.com/amp/post/72035', '2026-05-18'],
 'b706': ['女人我最大／美人圈', 'https://www.beauty321.com/post/70635', '2026-07-09'], 'b687': ['女人我最大／美人圈', 'https://www.beauty321.com/post/68797', '2025-12-12'], 'b733': ['女人我最大／美人圈', 'https://www.beauty321.com/post/73355', '2026'],
 'm949': ['美麗佳人', 'https://www.marieclaire.com.tw/beauty/hair/94911', '2026 下半年'], 'm944': ['美麗佳人', 'https://www.marieclaire.com.tw/beauty/hair/94497', '2026 夏'],
 'gq1': ['GQ Korea', 'https://www.gqkorea.co.kr/?p=356965', '2026-01-26'], 'gq2': ['GQ Korea', 'https://www.gqkorea.co.kr/?p=357017', '2026-01-30'], 'gq3': ['GQ Korea', 'https://www.gqkorea.co.kr/?p=365479', '2026-03-13'],
 'mq1': ['MAQUIA', 'https://maquia.hpplus.jp/catalog/hair/116820/', '2026'], 'mq2': ['MAQUIA', 'https://maquia.hpplus.jp/catalog/hair/116818/', '2026'], 'mq3': ['MAQUIA', 'https://maquia.hpplus.jp/catalog/hair/119619/', '2026'], 'mq4': ['MAQUIA', 'https://maquia.hpplus.jp/catalog/hair/120902/', '2026'], 'mq5': ['MAQUIA', 'https://maquia.hpplus.jp/catalog/hair/116120/', '2026 春'],
 'ba': ['BAILA', 'https://baila.hpplus.jp/beauty/haircatalog/85172', '2026 冬'], 'fsm': ['FASHIONSNAP', 'https://www.fashionsnap.com/article/2026-mens-medium/', '2026-01-11'], 'fsv': ['FASHIONSNAP', 'https://www.fashionsnap.com/article/2026-mens-veryshort/', '2026'], 'fj': ['FUN! JAPAN', 'https://www.fun-japan.jp/jp/articles/13169', '2026'],
 'mc1': ['Marie Claire US', 'https://www.marieclaire.com/beauty/hair/best-haircut-trends-2026/', '2026-01-06'], 'mc2': ['Marie Claire US', 'https://www.marieclaire.com/beauty/hair/best-spring-2026-haircut-trends/', '2026-02-11'], 'r29': ['Refinery29', 'https://www.refinery29.com/en-au/haircut-trends-2026', '2026 趨勢'],
 'www': ['Who What Wear UK', 'https://www.whowhatwear.com/uk/beauty/hair/short-hair-trends-2026', '2026'], 'mrp': ['MR PORTER', 'https://www.mrporter.com/en-pl/journal/grooming/hair-microtrends-men-25467668', '2026-04-14']}
# id|性別|地區|中文|英文|當地或日常稱呼|長度|捲度|臉型(小寫*＝文章有寫)|髮質|線稿 end,vol,瀏海,紋理,分線,層次,推剪|瀏海/頂/側/後頸 cm|推剪|分鐘|週|剪燙重點|整理|來源
T = '''
contour-bob|f|KR|輪廓鮑伯|Contour bob|윤곽 보브|s|st|圓方菱*|中等到偏多|-1,2,see,in,l,1,0|9,20,18,9||8|6|下巴附近收弧，耳前留細碎髮束修飾顴骨。|吹風時髮尾往內帶，側邊可塞耳後。|b727
tiered-bob|f|KR|堆疊鮑伯|Tiered bob|단차 보브|s|st|長*|細軟、髮量少|-2,3,full,in,n,3,0|8,16,15,6||10|6|後腦做層次堆疊出圓弧，外輪廓維持整齊。|後腦髮根逆吹，撐起圓度。|b727
cloud-bob|f|KR|雲朵短髮|Cloud bob|구름 단발|s|pm|圓*|細軟到中等|-1,3,see,wave,n,2,0|8,18,17,9||10|7|輕層次搭配大捲度，捲子避開髮根。|八分乾後用手抓鬆，不要梳開。|b727
jelly-perm|f|KR|果凍燙短髮|Glossy jelly perm bob|젤리펌 단발|s|pm|蛋長*|中等，受損少|0,2,side,wave,l,1,0|14,22,20,11||12|8|捲度大而一致，重點在光澤和彈性。|擦護髮油後順著捲度吹乾。|b727
tuck-bob|f|KR|耳掛短髮|Ear-tuck bob|귀걸이 단발|s|st|方圓*|都適合|-3,1,side,st,l,1,0|15,19,16,7||5|6|塞到耳後仍要有型，耳前保留幾束細髮。|塞耳後，用少量髮蠟壓住翹起的地方。|b727
eggroll-bob|f|KR|蛋捲短髮|Soft roll bob|에그롤 단발|s|pm|圓方長菱蛋*|中等到偏多|0,2,see,in,n,0,0|9,24,22,12||12|8|整圈捲度圓潤乾淨，不強調層次。|用大圓梳把髮尾捲進去，再吹冷風定型。|b727
effortless-bob|f|KR|鬆弛感鮑伯|Effortless bob|내추럴 보브|s|st|方蛋*|都適合|1,1,side,out,l,1,0|17,23,21,12||3|7|保留原本髮流，只讓髮尾稍微外翹。|自然風乾，髮尾抹一點乳霜。|b727
clavi-cut|u|KR|極簡鎖骨髮|Clavicle cut|쇄골 단발|m|st|圓方長菱蛋*|都適合|9,1,curt,st,c,1,0|20,32,31,25||5|8|長度到鎖骨，線條乾淨，臉周輕剪。|順毛流吹乾，髮尾上護髮油。|b727
feather-short|f|KR|羽毛層次短髮|Feather layered short|페더 숏컷|s|st|圓蛋*|中等到偏多|-4,3,see,out,l,3,0|8,13,11,8||8|5|表面剪出羽毛般的細層次，髮尾輕薄。|手指撥出方向，髮尾抹髮蠟。|b720
hush-cut|f|KR|赫西剪|Hush cut|허쉬컷|m|st|圓方菱|中等到偏多|14,3,split,out,c,3,0|16,22,30,34||10|8|從上到下大量層次，髮尾輕而不薄。|髮根吹蓬，髮尾用離子夾帶出方向。|m944
choppy-long|f|KR|碎剪層次長髮|Choppy layered long|레이어드 롱|l|st|長菱*|厚重、髮量多|20,2,split,st,c,3,0|18,28,42,44||8|10|不規則碎剪，減輕長髮的重量。|中分後吹順，不用刻意做捲度。|b720
soft-wolf|u|KR|柔和狼尾剪|Soft wolf cut|소프트 울프컷|m|st|圓*|都適合|10,3,split,out,c,3,0|13,14,20,24||10|7|上層短、後頸留長，銜接要柔和。|頂部吹蓬，後頸往外撥。|b720
split-fringe|f|KR|八字瀏海層次髮|Face-framing layers|사이드뱅 레이어드|l|st|方圓*|都適合|20,2,split,in,c,2,0|16,30,40,42||10|8|從顴骨高度開始剪臉周層次。|瀏海用大捲子往後捲 5 分鐘。|b720
inward-mid|f|KR|內彎中長髮|Inward medium cut|C컬 중단발|m|st|圓方長菱蛋*|髮量多、自然捲|10,1,curt,in,c,0,0|20,34,33,27||8|9|低層次保留厚度，髮尾微內彎。|圓梳帶內彎，最後吹冷風。|b720
flip-short|f|KR|外翹短髮|Flipped short cut|바깥말음 단발|s|st|圓*|都適合|2,2,see,out,n,2,0|9,20,19,14||8|7|髮尾輕層次，讓外翹自然成形。|用離子夾把髮尾往外帶一下。|b720
airy-layers|f|KR|空氣感高層次|Airy high layers|에어리 레이어드|l|pm|長方*|厚重、髮量多|20,3,curt,wave,c,3,0|20,24,40,43||12|9|高層次讓髮絲之間有空隙，再加輕捲。|抹造型乳後用烘罩吹乾。|b720
jellyfish-mid|f|TW|水母頭鎖骨髮|Jellyfish cut|水母頭|m|st|方長*|直髮、髮量多|11,3,full,in,n,2,0|8,16,30,28||12|6|上層像短鮑伯、下層留長，兩段要分明。|上層內彎，下層吹直。|b706
line-bob|f|TW|日系直線鮑伯|One-line bob|切りっぱなしボブ|s|st|長蛋*|直髮、中等髮量|-1,0,none,st,c,0,0|22,24,20,9||5|6|外輪廓一刀剪齊，不打層次。|吹直後上護髮油。|b706
over-ear-bob|f|TW|耳上鮑伯|Above-ear bob|耳上短鮑伯|s|st|蛋圓方*|都適合|-6,2,full,in,n,1,0|7,14,10,4||8|5|髮尾在耳朵上緣收弧，後頸剪服貼。|髮尾輕收，瀏海用手指撥散。|b706
retro-perm|f|TW|短髮復古燙|Retro short perm|復古捲短髮|s|pm|方圓*|細軟到中等|-1,1,side,curl,l,2,0|13,17,16,9||12|8|小到中捲度，頂部不要捲太緊。|抹慕絲後自然乾，不要用梳子。|b706
kitten-short|f|TW|小貓短髮|Kitten cut|小貓短髮|s|st|圓蛋|細軟到中等|-4,2,see,out,n,3,0|7,11,10,9||6|5|短而柔軟，後頸留一點長度。|手指抓鬆，後頸往外撥。|m949
kubire-mid|f|JP|收腰中長髮|Kubire medium|くびれミディアム|m|st|圓方|都適合|8,2,see,kub,l,2,0|9,22,28,26||12|8|頸部收窄、髮尾外翹，形成菱形輪廓。|中段往內、髮尾往外各夾一次。|mq1
kubire-bob|f|JP|收腰鮑伯|Kubire bob|くびれボブ|s|st|圓長|都適合|2,2,see,kub,l,2,0|9,18,20,13||12|7|臉頰外側有圓度，頸部收緊。|側邊內彎，髮尾外翹。|mq2
sotohane-mid|f|JP|外翹中長髮|Flicked medium|外ハネミディアム|m|st|圓長|容易外翹的髮質|7,2,see,out,l,2,0|9,24,28,24||10|8|臉周從嘴唇高度開始剪層次。|底部外翹，表面內彎。|mq3
soft-wolf-bob|f|JP|柔和狼尾鮑伯|Soft wolf bob|ソフトウルフボブ|s|pm|圓菱|都適合|3,3,see,wave,l,3,0|10,15,18,15||10|7|鮑伯的圓度加上狼尾的輕盈髮尾。|用造型乳抓出不規則髮束。|ba
wolf-short|f|JP|短狼尾|Short wolf|ショートウルフ|s|st|圓方|都適合|0,3,side,out,l,3,0|12,12,13,12||8|6|臉周層次遮住輪廓，後頸外翹。|後頸往外撥，頂部吹蓬。|mq4
mash-short|f|JP|蘑菇短髮|Mash short|マッシュショート|s|st|蛋長|中等到偏多|-6,3,full,in,n,1,0|8,12,9,4||6|5|整圈圓弧銜接瀏海，後頸收緊。|由上往下吹，保持圓度。|mq5
french-bob|f|US|法式鮑伯|French bob|French girl bob|s|cu|蛋長|自然捲、波浪髮|-4,2,full,wave,n,1,0|7,17,14,6||6|6|長度在嘴唇到下巴，保留天然紋理。|噴海鹽水後自然乾。|mc2
butterfly|f|US|蝴蝶剪|Butterfly cut|Butterfly cut|l|st|圓方長|髮量多、偏長|20,3,curt,out,c,3,0|22,20,42,46||15|10|上層短、下層長，臉周像翅膀往外。|大捲子往後捲，放涼再拆。|mc2
lob|f|US|長鮑伯|The It Girl lob|Lob|m|st|圓方長菱蛋|都適合|6,1,none,st,l,0,0|27,30,28,21||6|8|長度在肩膀上下，前面略長。|吹順即可，也可以加微彎。|mc1
flippy-bob|f|US|翹尾鮑伯|Flippy bob|Flippy bob|s|st|長蛋|直髮到微捲|1,2,side,out,l,1,0|18,21,20,11||10|7|髮尾保留厚度，才翹得漂亮。|圓梳往外翻，噴定型液。|mc1
modern-shag|u|US|現代雪格|Modern shag|Shag|m|cu|長方菱|自然捲、波浪髮|12,3,curt,wave,c,3,0|13,15,24,28||6|9|頂部和臉周層次多，髮尾輕。|海鹽水抓鬆，自然乾。|r29
grown-pixie|f|US|微長精靈短髮|Grown-out pixie|Pixie|s|st|蛋菱|細軟到中等|-8,2,side,tex,l,3,0|12,10,6,4||5|5|瀏海和鬢角留長，後頸剪貼合。|少量髮蠟抓出方向。|mc2
bixie|f|US|鮑伯精靈短髮|Bixie cut|Bixie|s|st|圓蛋菱|都適合|-5,2,side,tex,l,3,0|14,12,10,5||6|6|介於鮑伯和精靈短髮，耳邊留髮束。|手指吹乾，髮尾抹髮蠟。|r29
bouncy-layers|f|US|彈力長層次|Long layers with bounce|Blowout layers|l|pm|長方菱蛋|中等到偏多|20,3,curt,wave,c,2,0|24,30,46,48||20|10|長度保留，下巴以下開始層次。|大圓梳分區吹出彈性。|mc1
precision-bob|f|EU|精準鮑伯|Precision bob|Precision bob|s|st|蛋長|直髮|-1,0,none,st,c,0,0|22,24,20,8||8|5|線條銳利、左右等長。|離子夾順直，上亮澤噴霧。|www
micro-bob|f|EU|超短鮑伯|Micro bob|Micro bob|s|st|蛋菱|中等到偏多|-5,1,micro,in,n,0,0|4,17,12,4||6|5|長度在嘴唇上方，後頸乾淨。|髮尾微收，瀏海保持短而齊。|www
micro-fringe-cap|m|TW|微分碎蓋|Soft textured fringe|微分碎蓋|s|st|長蛋|直髮、偏軟|-9,3,split,tex,c,2,1|10,11,4,2|6 分漸層|8|4|瀏海微微分開，兩側壓低。|髮根逆吹，瀏海用夾子固定兩分鐘。|b687
c-curl-men|m|KR|C 字彎燙|C-curl perm|C컬펌|s|pm|長蛋|直髮、容易塌|-8,3,comma,wave,l,1,1|12,13,6,3|9 分漸層|8|6|只燙髮中到髮尾，彎度像英文字母 C。|往兩側撥開吹乾。|b687
wavy-mid-men|m|KR|微捲中長髮|Wavy medium|웨이브 중단발|m|pm|長方菱|髮量多、直髮*|1,2,curt,wave,c,2,0|18,18,16,13||8|8|捲度大而不規則，髮尾要輕。|造型乳抓鬆，自然乾。|b687
side-texture|m|TW|兩側短側分紋理|Side-part texture|兩側短|s|st|圓*|都適合|-9,3,up,tex,l,2,2|9,9,2,1|3 到 6 分|6|3|側邊推短，拉長圓臉的比例。|往上往側邊抓，用霧面髮蠟。|b687
fade-buzz|m|TW|漸層寸頭|Faded buzz cut|漸層寸頭|s|st|方蛋|都適合|-10,0,none,buzz,n,0,3|0.9,0.9,0.3,0.1|1 到 9 分漸層|1|2|由下往上漸層，額頭線修齊。|不必造型，注意頭皮防曬。|b687
slick-back|m|TW|油頭|Slick back|All back|s|st|圓蛋方|中等到偏多|-9,2,back,st,n,0,2|13,13,3,1|3 到 9 分|8|3|頂部留足長度，往後梳要服貼。|吹出往後的方向，再上髮油。|b733
textured-crop|m|KR|紋理短剪|Textured crop|텍스처 크롭컷|s|st|長蛋|硬髮、側邊易膨|-10,1,micro,tex,n,2,2|4,5,2,1|3 到 6 分|4|3|頂部碎剪出紋理，短瀏海往前。|少量髮蠟抓出顆粒感。|gq2
semi-shag|m|KR|半雪格剪|Semi shag|세미 샤기컷|m|st|圓方菱|都適合|-3,3,split,out,c,3,0|13,13,12,12||8|6|層次明顯，但不做到太野。|吹蓬頂部，髮尾往外撥。|gq2
soft-mullet|m|KR|柔和鯔魚頭|Soft mullet|소프트 멀릿|m|st|方菱蛋|自然捲、波浪髮|1,2,side,wave,l,2,1|9,9,5,11|9 分漸層|6|5|側邊短、後頸留長，前後差距小。|海鹽水抓出紋理。|gq1
burst-fade|m|KR|環耳漸層|Burst fade|버스트 페이드|s|cu|圓方|捲髮、有紋理*|-9,3,up,curl,n,1,3|7,7,1,2|耳周 0 到 6 分|4|2|繞著耳朵推出圓形漸層。|捲髮霜抹勻，自然乾。|gq1
buzz-cut|m|KR|寸頭|Buzz cut|버즈 컷|s|st|方蛋|都適合|-10,0,none,buzz,n,0,1|0.6,0.6,0.6,0.6|6 分|1|3|整頭同長，看重頭型。|不用造型。|gq1
crew-cut|m|KR|平頭短髮|Crew cut|크루 컷|s|st|圓方蛋|直髮、硬髮|-10,1,up,tex,n,0,2|3,3,1.5,0.6|3 到 6 分|2|3|前面略長、往後漸短，兩側貼緊。|霧面髮泥往上推。|gq1
caesar-cut|m|KR|凱薩頭|Caesar cut|시저 컷|s|st|長蛋|髮量少、額頭高|-10,0,micro,st,n,0,1|2.5,3,1.5,1|6 到 9 分|2|3|短瀏海水平剪齊，往前梳。|往前吹順，上一點髮泥。|gq1
bowl-cut|u|KR|圓蓋頭|Bowl cut|보울 컷|s|st|蛋菱|直髮|-8,2,full,in,n,0,1|7,11,6,2|9 分|5|4|瀏海和側邊連成一圈，下方收短。|由上往下吹順。|gq1
center-part-men|m|KR|男生中分|Center part|센터 파트|s|st|蛋方|直髮到微捲|-7,3,curt,in,c,1,1|15,15,8,3|9 分漸層|8|5|瀏海到鼻尖，從中間分開。|分線逆吹，再往兩側帶弧度。|gq3
mash-perm-men|m|JP|蘑菇燙|Mash with soft perm|マッシュ×ニュアンスパーマ|s|pm|長蛋菱|直髮、容易塌|-8,3,see,wave,n,2,1|9,11,6,3|9 分漸層|7|6|蘑菇頭底型加層次，再燙柔和捲度。|抓鬆後自然乾。|fj
wolf-perm-men|m|JP|狼尾捲髮|Wolf perm|外国人風ウルフパーマ|m|cu|圓蛋方菱*|都適合|3,1,curt,curl,c,3,0|14,14,14,15||7|8|頂部不要剪太短，捲度要明顯。|捲髮慕絲抓捏後自然乾。|fsm
very-short|m|JP|不推剪極短髮|Very short, no clipper|刈り上げないベリーショート|s|st|蛋*|軟髮、自然捲*|-10,1,micro,tex,n,2,0|4,4,2,1.5|不推剪|3|4|全程用剪刀，邊緣柔和。|噴海鹽水抓出髮束。|fsv
spiky-short|m|JP|千禧刺蝟短髮|2000s spiky short|2000年代風スパイキーショート|s|st|圓蛋*|硬髮、直髮*|-9,3,up,spike,n,3,0|7,7,5,3||6|4|頂部剪出長短差，才立得起來。|髮油抓出一束束的尖角。|fsv
taper-fade|m|EU|低漸層短髮|Taper fade|Taper fade|s|cu|圓方蛋|都適合|-9,2,up,tex,n,1,2|6,6,3,0.5|0 到 6 分|4|2|只在鬢角和後頸做漸層，頂部留紋理。|少量髮泥抓鬆。|mrp
cornrows|u|EU|貼頭辮|Cornrows|Cornrows|m|cu|蛋方|捲髮或夠長的頭髮|4,0,back,braid,n,0,0|16,16,16,18||2|4|貼著頭皮編，張力不要太大。|睡前包頭巾，頭皮保濕。|mrp
'''
C = '''
自然黑|1C1715|1|0|1.0|中|q|12|幾乎不變|新髮長出再補
藍黑|171B2A|1|b|1.1|冷|q|8|藍調先退，剩深棕黑|每 8 週補色調
深棕|3B2A22|3|0|3.0|中|q|10|稍微變暖|每 8 到 10 週補髮根
巧克力棕|4E342A|4|g|4.35|暖|q|8|變成偏紅的棕色|每 8 週補髮根
栗子棕|6A3F30|5|r|5.45|暖|q|7|紅調退去，變暖棕|每 6 到 8 週補色
酒紅|5E2430|4|r|4.65|暖|q|5|變成帶粉的棕色|搭配護色洗髮，每 5 週補色
玫瑰棕|8A5A55|6|v|6.52|中|q|5|粉調退去，剩暖棕|每 5 到 6 週補色調
奶茶棕|A07D62|7|a|7.13|中|q|5|變黃、變亮|用紫色洗髮精，每 5 週補色調
亞麻棕|94816A|7|m|7.71|冷|q|4|綠灰退去，變黃棕|每 4 到 5 週補色調
霧灰棕|8B817A|7|a|7.1|冷|q|3|灰調先退，露出黃棕|每 3 到 4 週補色調
蜂蜜棕|B48756|8|g|8.3|暖|q|7|變成偏黃的金棕|每 6 到 8 週補髮根
米金|D3B98F|9|g|9.13|中|q|4|變黃|用紫色洗髮精，每 4 週補色調
冷黑茶|2A2320|2|a|2.1|冷|x|10|變成深棕|每 10 週補髮根
摩卡棕|5A4336|5|a|5.13|中|x|7|稍微變暖|每 6 到 8 週補色
焦糖棕|8F5B34|6|g|6.34|暖|x|7|橘調變淡|每 6 到 8 週補髮根
赤銅|9A4A2A|6|c|6.44|暖|x|4|很快變淺橘|護色洗髮，每 4 週補色
橄欖棕|5F5640|5|m|5.71|冷|x|5|綠調退去，變暖棕|每 5 週補色調
粉棕|A8766B|7|v|7.52|中|x|4|粉調退去，剩米棕|每 4 週補色調
櫻桃紅|7A1F2B|5|r|5.66|暖|x|4|變成淺紅棕|護色洗髮，每 4 週補色
莓果紫|5B3247|4|v|4.26|冷|x|5|變成紅棕|每 5 週補色調
深霧藍|2F3F55|4|b|4.11|冷|x|4|藍調退成灰綠|每 3 到 4 週補色調
銀灰|B4B2B0|9|a|9.11|冷|x|2|很快變黃|紫色洗髮精，每 2 到 3 週補色調
薰衣草灰|A79BAA|9|v|9.21|冷|x|2|退成米黃|每 2 到 3 週補色調
白金|E9DEC9|10|a|10.1|冷|x|3|變黃|紫色洗髮精，每 3 到 4 週補髮根
'''
L = {'s': '短髮', 'm': '中長髮', 'l': '長髮'}; S = []; ids = set()
for r in T.strip().split('\n'):
    v = r.split('|'); assert len(v) == 18, (len(v), v[0]); i = v[0]; assert i not in ids and re.fullmatch(r'[a-z0-9-]+', i); ids.add(i)
    d = v[10].split(','); d = [int(d[0]), int(d[1]), d[2], d[3], d[4], int(d[5]), int(d[6])]; cm = [float(x) for x in v[11].split(',')]; assert len(d) == 7 and len(cm) == 4 and v[17] in SRC and len(v[15]) <= 26 and len(v[16]) <= 26, v[0]
    S.append({'id': i, 'g': v[1], 'c': v[2], 'n': v[3], 'en': v[4], 'al': v[5], 'l': v[6], 'x': v[7], 'f': v[8].rstrip('*'), 'fs': v[8].endswith('*'), 'h': v[9].rstrip('*'), 'hs': v[9].endswith('*'), 'd': d, 'cm': cm, 'k': v[12], 'm': int(v[13]), 'w': int(v[14]), 'cut': v[15], 'sty': v[16], 's': v[17]})
K = []
for r in C.strip().split('\n'):
    v = r.split('|'); assert len(v) == 10, r; K.append({'n': v[0], 'x': '#' + v[1], 'lv': int(v[2]), 't': v[3], 'no': v[4], 'w': v[5], 'q': v[6] == 'q', 'wk': int(v[7]), 'fade': v[8], 'fix': v[9]})
assert sum(k['q'] for k in K) == 12
# 顯示順序：高層次、狼尾、紋理這類近年主流放前面；每款配一個示範髮色
TOP = 'hush-cut butterfly micro-fringe-cap soft-wolf choppy-long c-curl-men airy-layers contour-bob center-part-men split-fringe cloud-bob soft-mullet kubire-mid textured-crop feather-short modern-shag wolf-perm-men bixie jellyfish-mid taper-fade clavi-cut semi-shag flippy-bob mash-perm-men kitten-short bouncy-layers burst-fade sotohane-mid effortless-bob side-texture'.split(); assert set(TOP) <= ids
S.sort(key=lambda s: TOP.index(s['id']) if s['id'] in TOP else 99)
HX = {'f': ['#8a6a55', '#7a6a60', '#a07d62', '#5a4336', '#8f6b4a', '#3b2a22', '#94816a', '#6a3f30'], 'm': ['#3b2a22', '#2e2623', '#5a4336', '#4e342a'], 'u': ['#5a4336', '#7a6a60', '#3b2a22']}; cn = Counter()
for s in S: g = s['g']; s['hx'] = HX[g][cn[g] % len(HX[g])]; cn[g] += 1
json.dump({'v': 2, 'day': DAY, 'src': SRC, 'styles': S, 'colors': K}, open(os.path.join(here, 'hairstyles.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(S), '款', Counter(s['g'] for s in S), Counter(s['c'] for s in S), Counter(s['l'] for s in S), len(K), '色')
