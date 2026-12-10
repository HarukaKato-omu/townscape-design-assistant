"""Generate fictitious Form 2 reports (.docx) for trying the pipeline.

    python sample/make_sample.py

Writes sample/reports/sample_01.docx ... sample_06.docx. Blocks, projects,
opinions and responses are invented; the table layout follows the Shutoku
Form 2 (addressee table, outline table, opinion/response table with an
example row, remarks table, submission check). None of the text comes from a
real meeting.
"""

from __future__ import annotations

import os

from docx import Document

HERE = os.path.dirname(os.path.abspath(__file__))

REPORTS = [
    {   # guesthouse, unmanned, 2 deferred by remarks
        "block": "桜町", "year": 2023, "outline": "簡易宿所（ゲストハウス）の新築。木造2階建、客室4室、定員10名。フロントは設けず無人で運営し、管理会社が駆け付ける。",
        "pairs": [
            ("軒裏は周囲の町家に合わせて濃い色にして欲しい。", "軒天は濃茶色の塗装とし、立面図に明記します。"),
            ("道路側に室外機が見えないようにして下さい。", "室外機は建物北側の隣地側に配置し、道路からは見えません。"),
            ("無人で運営するなら、夜間に騒いだときに誰が駆け付けるのか。", "管理会社が30分以内に駆け付ける体制を取ります。連絡先は町内会に書面でお渡しします。"),
            ("宿泊者の喫煙場所はどうするのか。路上で吸われると困る。", "建物内は禁煙とし、喫煙場所は設けません。路上喫煙については注意喚起の掲示を検討させていただきます。"),
            ("ゴミ置場の位置と、収集日の管理はどうするのか。", "ゴミは敷地内の専用置場に保管し、管理会社が収集日に出します。"),
            ("町内会に加入して欲しい。", "加入します。"),
            ("定員を減らせないか。", "計画どおり10名とさせていただきます。ご理解をお願いします。"),
        ],
        "remarks": ["意見4に対する回答は検討中。後日回答する。"],
    },
    {   # apartment
        "block": "梅町", "year": 2022, "outline": "共同住宅（賃貸マンション）の新築。鉄筋コンクリート造5階建、住戸数18戸。",
        "pairs": [
            ("外壁の色は白すぎないようにして欲しい。", "外壁は落ち着いたベージュ系とし、色見本を次回お持ちします。"),
            ("1階の壁面の位置を隣の町家と揃えて欲しい。", "1階は道路境界から隣家と同じ位置に壁面を揃えます。"),
            ("駐輪場の出入口が狭い道に面しているが、安全対策は。", "出入口にカーブミラーを設置します。"),
            ("工事車両の経路と時間を教えて欲しい。", "工事説明会で工程表と経路図をお示しします。"),
            ("隣家の窓と向き合う窓は目隠しをして欲しい。", "隣地側の窓は型ガラスとし、目隠しルーバーを検討させていただきます。"),
            ("入居者にも町内会に入ってもらえるのか。", "管理会社を通じて入居時に案内します。"),
        ],
        "remarks": [],
    },
    {   # hotel
        "block": "松町", "year": 2019, "outline": "ホテルの新築。鉄骨造6階建、客室48室。フロントに24時間スタッフが常駐する。",
        "pairs": [
            ("通り側の照明を夜間も点けて、暗がりを作らないで欲しい。", "エントランス脇に足元灯を設け、夜間は点灯します。"),
            ("キュービクルが通りから見えないようにして下さい。", "キュービクルは屋上に設置し、通りからは見えません。"),
            ("協定書を町内会と結んで欲しい。", "営業開始前に協定書を締結します。"),
            ("搬入車両は何時ごろか。狭い道で危ない。", "搬入は午前10時から午後4時の間とし、誘導員を配置します。"),
            ("屋根は平入りにして欲しい。", "6階建のため勾配屋根は設けませんが、最上階のパラペットで軒のラインを表現することを検討します。"),
        ],
        "remarks": ["意見5に対する回答は、設計者と相談中。"],
    },
    {   # detached house
        "block": "竹町", "year": 2021, "outline": "専用住宅（個人住宅）の建替え。木造2階建。",
        "pairs": [
            ("格子など町家の要素を取り入れて欲しい。", "1階の窓に木製の格子を設けます。"),
            ("塀は少しセットバックして道を広くできないか。", "構造上、セットバックはできません。"),
            ("工事中の駐車はどうするのか。", "敷地内に駐車し、路上駐車はしません。"),
        ],
        "remarks": [],
    },
    {   # short-term rental
        "block": "桜町", "year": 2024, "outline": "住宅宿泊事業（民泊）への用途変更。既存の町家を改修し、一棟貸しで運営する。常駐はしない。",
        "pairs": [
            ("ゴミを宿泊者が勝手に出すと困る。", "ゴミは管理者が回収し、宿泊者には出させません。"),
            ("騒音の苦情はどこに言えばよいのか。", "24時間の連絡先を掲示し、町内会にも書面でお渡しします。"),
            ("宿泊者の喫煙は。", "全館禁煙とします。"),
            ("近所への挨拶はしてもらえるのか。", "営業開始前に両隣と向かいにご挨拶に伺います。"),
        ],
        "remarks": [],
    },
    {   # office / retail, same project as a follow-up meeting
        "block": "梅町", "year": 2022, "outline": "事務所兼店舗の新築。鉄骨造3階建。1階は飲食店。",
        "pairs": [
            ("飲食店の排気の向きと臭いの対策を教えて欲しい。", "排気は屋上から排出し、脱臭装置を設置します。"),
            ("看板は派手にしないで欲しい。", "看板は木製で、照明は内照式にしません。"),
            ("ゴミ置場は道路側に置かないで下さい。", "ゴミ置場は建物裏側に設けます。"),
            ("営業時間は何時までか。", "午後10時までです。"),
        ],
        "remarks": [],
    },
]


def make_doc(rep: dict, path: str):
    d = Document()
    d.add_paragraph("○○景観づくり協議会 - 様式2")
    d.add_paragraph("○○景観づくり相談会での意見聴取報告書")
    t = d.add_table(rows=2, cols=2)
    t.cell(0, 0).text = "（宛先）京都市長"; t.cell(0, 1).text = f"{rep['year']}年　月　日"
    t.cell(1, 0).text = "申請者の住所\n（架空）"; t.cell(1, 1).text = "申請者の氏名\n（架空）"
    d.add_paragraph("（１）概要")
    t = d.add_table(rows=7, cols=3)
    t.cell(0, 0).merge(t.cell(0, 2)).text = "京都市市街地景観整備条例第47条第2項の規定により、意見の聴取の状況を報告します。"
    t.cell(1, 0).text = "敷地"; t.cell(1, 1).text = "地名及び地番"; t.cell(1, 2).text = f"京都市下京区　○○通○○上る　{rep['block']}　○番地"
    t.cell(2, 0).text = "敷地"; t.cell(2, 1).text = "面　積"; t.cell(2, 2).text = "○○㎡"
    t.cell(3, 0).text = "計画の概要"; t.cell(3, 1).merge(t.cell(3, 2)).text = rep["outline"]
    t.cell(4, 0).text = "意見聴取\nの内容"; t.cell(4, 1).text = "日　時"; t.cell(4, 2).text = f"{rep['year']}年　○月　○日（19時30分から21時00分）"
    t.cell(5, 0).text = "意見聴取\nの内容"; t.cell(5, 1).text = "場　所"; t.cell(5, 2).text = "○○会館"
    t.cell(6, 0).text = "意見聴取\nの内容"; t.cell(6, 1).text = "参加者"; t.cell(6, 2).text = f"事業主：2名\n{rep['block']}：6名\n協議会：3名"
    d.add_paragraph("（２）相談会での意見と回答")
    rows = 2 + 2 * max(10, len(rep["pairs"]))
    t = d.add_table(rows=rows, cols=3)
    t.cell(0, 0).text = "(例)"; t.cell(0, 1).text = "意見"; t.cell(0, 2).text = "□□町らしい魅力は、緑が豊かなことである。この計画も、道路側に植栽をして欲しい。"
    t.cell(1, 0).text = "(例)"; t.cell(1, 1).text = "回答"; t.cell(1, 2).text = "□□町の緑が連続するように、建物東側に植栽を計画します。"
    for i in range(max(10, len(rep["pairs"]))):
        o, a = rep["pairs"][i] if i < len(rep["pairs"]) else ("", "")
        t.cell(2 + 2 * i, 0).text = str(i + 1); t.cell(2 + 2 * i, 1).text = "意見"; t.cell(2 + 2 * i, 2).text = o
        t.cell(3 + 2 * i, 0).text = str(i + 1); t.cell(3 + 2 * i, 1).text = "回答"; t.cell(3 + 2 * i, 2).text = a
    d.add_paragraph("※注1：景観以外に関する意見も記載して下さい。")
    d.add_paragraph("（３）備考")
    t = d.add_table(rows=2, cols=1)
    t.cell(0, 0).text = "(例1) 意見Xに対する回答は検討中。　　月　　日までに回答する。\n(例2) 意見Yに対する回答は、参加者（　　氏）と相談中。"
    t.cell(1, 0).text = "\n".join("・" + r for r in rep["remarks"]) or "・"
    d.add_paragraph("（４）協議会会長への提出")
    t = d.add_table(rows=1, cols=1)
    t.cell(0, 0).text = "□ 本意見聴取報告書を、○○景観づくり協議会会長に提出しました。"
    d.save(path)


def main():
    out = os.path.join(HERE, "reports")
    os.makedirs(out, exist_ok=True)
    for i, rep in enumerate(REPORTS, 1):
        p = os.path.join(out, f"sample_{i:02d}.docx")
        make_doc(rep, p)
        print("wrote", p)


if __name__ == "__main__":
    main()
