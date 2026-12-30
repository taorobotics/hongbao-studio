"""Build the local UI font from the full variable Noto Sans SC release."""
from pathlib import Path
import json
from argparse import ArgumentParser
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

assets=Path(__file__).resolve().parents[1]/"skills/hongbao-studio/assets"
parser=ArgumentParser(description=__doc__)
parser.add_argument("font",type=Path,help="Path to NotoSansSC.ttf")
args=parser.parse_args()
names=("studio.html","studio.js","generator.js","studio.css","templates.json")
copy="".join((assets/name).read_text(encoding="utf-8") for name in names)
copy+="新年快乐幸福安康阖家团圆羊年大吉万事如意平安喜乐财源广进好运连连恭喜发财福满家门月圆人亦圆福气吉祥大展宏图事事顺心有余开泰三阳洋洋得意长乐未央盛世福临岁岁欢喜笑口常开"
points={ord(c) for c in copy if (ord(c)>255 or c=="·") and not c.isspace()}
options=subset.Options()
options.name_IDs=['*']
options.hinting=False
options.drop_tables+=['BASE','vhea','vmtx']
with TTFont(args.font, recalcTimestamp=False) as font:
    missing=points-set(font.getBestCmap())
    if missing:
        raise ValueError("Missing " + "".join(map(chr,sorted(missing))))
    cut=subset.Subsetter(options=options)
    cut.populate(unicodes=points)
    cut.subset(font)
    for weight, suffix in ((450, ""), (650, "-medium"), (850, "-bold")):
        instance=instantiateVariableFont(font,{"wght":weight})
        instance.flavor="woff2"
        instance.save(assets/f"fonts/noto-sans-sc{suffix}.woff2")
with TTFont(args.font.with_name("Manrope.ttf"), recalcTimestamp=False) as latin:
    for weight, suffix in ((450, ""), (650, "-medium"), (800, "-bold")):
        instance=instantiateVariableFont(latin,{"wght":weight})
        instance.flavor="woff2"
        instance.save(assets/f"fonts/manrope{suffix}.woff2")
print(len(points),"glyph codes")
for locale,region in (("zh-Hant","TC"),("ja","JP")):
    path=assets/"locales"/(locale+".json")
    text="".join(json.loads(path.read_text(encoding="utf-8")).values())+"繁體中文日本語·"
    with TTFont(args.font.with_name(f"NotoSans{region}.ttf"), recalcTimestamp=False) as font:
        codes={ord(c) for c in text if (ord(c)>255 or c=="·") and not c.isspace()}
        missing=codes-set(font.getBestCmap())
        if missing:
            raise ValueError(f"{region} missing " + "".join(map(chr,sorted(missing))))
        cut=subset.Subsetter(options=options)
        cut.populate(unicodes=codes)
        cut.subset(font)
        for weight,suffix in ((450,""),(650,"-medium"),(850,"-bold")):
            instance=instantiateVariableFont(font,{"wght":weight})
            instance.flavor="woff2"
            instance.save(assets/"fonts"/f"noto-sans-{region.lower()}{suffix}.woff2")
        print(region,len(codes),"glyph codes")
