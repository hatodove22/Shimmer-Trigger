# Shimmer Trigger

**日本語** | [English](README_EN.md)

**映像・生体信号計測の時刻同期用 USB トリガ / 非公式・独立研究用試作機**

<img src="docs/images/hero_assembled.png" width="80%" alt="Shimmer Trigger assembled CAD">

> 本装置はShimmerとの互換性を意図して独自に設計した非公式の研究用アクセサリです。Shimmer Research（Shimmer Sensing）の製品ではなく，同社による設計・承認・推奨・認証を受けたものではありません。

PCからUSBシリアルでトリガを送ると、可視光LEDの消灯とShimmerのアナログ入力へLOWパルスを同時に提示する。カメラ映像に写ったLEDの消灯区間をShimmerのADCトリガと対応付け、異なるデータ系列を整列するための装置。以前のUSBトリガと同じASCIIコマンドを使用する。

**最新版：専用ケーブル直付け基板とPLAスナップフィット筐体。** 基板Rev B2ではJSTヘッダと代替ジャックを省略し，未使用Ring線にも独立した捨てパッドを設け，従来の駆動回路・信号・ファームウェアおよびA4筐体を維持した。現時点では設計・ビルド・CAD・製造データを検証した研究試作で、実機・造形・耐久性・絶縁安全性は未検証。人体に電極を接続したShimmerや医療用途には使用しない。

## ダウンロード / Quick links

|内容|ファイル|
|---|---|
|製造用Gerber・ドリル|[Gerber ZIP](hardware/production/ShimmerTrigger_RevB_Gerber.zip)|
|JLCPCB 部品情報・座標|[BOM](hardware/production/BOM.csv) / [CPL](hardware/production/CPL.csv) / [見積時の部品と角度補正](docs/quote.md) / [全部品表](hardware/production/BOM_full.csv)|
|KiCad編集|[Project](hardware/ecad/ShimmerTrigger.kicad_pro) / [PCB](hardware/ecad/ShimmerTrigger.kicad_pcb) / [Schematic](hardware/ecad/ShimmerTrigger.kicad_sch)|
|筐体CAD|[全筐体STEP](mechanical/ShimmerTrigger_A4_Enclosure.step) / [配線＋基板＋筐体STEP](mechanical/ShimmerTrigger_RevB_A4_WireRouting.step) / [FreeCAD](mechanical/ShimmerTrigger_RevB_A4_WireRouting.FCStd) / [FreeCAD再生成スクリプト](mechanical/generate_enclosure.py)|
|底板／蓋 STEP|[Base](mechanical/ShimmerTrigger_A4_Base.step) / [Lid](mechanical/ShimmerTrigger_A4_Lid.step)|
|PLA 0.4 mm印刷用|[底板 STL](mechanical/print_ready/RevA4_PLA_base.stl) / [蓋 STL](mechanical/print_ready/RevA4_PLA_lid.stl) / [全クーポン](mechanical/print_ready/)|
|ファームウェア|[ソース](firmware/)（公開版はソース配布のみ） / [PC側サンプル](host/trigger.py)|
|設計資料|[日本語PDF](docs/ShimmerTrigger_RevB_DirectWire_JP.pdf) / [電気設計参照PDF](docs/schematic_RevB.pdf) / [検証記録](validation/)|

STEPは当方の筐体とPCB形状を中心に収録。メーカー配布のXIAOやKiCadパッケージのオリジナルSTEPについては再配布せず、公式モデルの入手先を下記に示す。公開版画像は実際のKiCad配置と独自に作成した部品の寸法代理モデルに基づく。メーカーSTEPの形状は含まない。

## 1. 仕様

|項目|値|
|---|---|
|MCU|Seeed Studio XIAO RP2040（直接はんだ付け、14キャステレーション）|
|PC接続・電源|USB-C、USB CDC 115200、5 V VBUS|
|コマンド|ASCII `1` 1バイト（改行不要、応答なし）|
|同期信号|通常LED点灯・ADC HIGH、トリガ時両者LOW、幅100 ms、回復時間40 ms、送信間隔150 ms以上推奨|
|Shimmer接続|専用4極TRRSケーブルを基板の4パッドへ直接はんだ付け（うち2つは独立した未接続パッド）、TIP=ADC、Sleeve=ISO_GND、Ring 1/2=NC|
|電圧|2.5 V系統の出力、通常 0–2.5 V、実際のHIGHはADC負荷・光結合器特性に依存|
|基板|48 × 60 × 1.6 mm、2層FR-4、片面実装|
|筐体|53 × 65 × 12.6 mm、本体＋ケーブル台座73 mm、LED頂部14.55 mm|
|固定|ネジなし。底板一体型の4か所の外向きスナップ、位置決めピン、蓋側受け|
|材料|PLA、ノズル0.4 mm、0.2 mm積層を想定|

## 2. 信号の流れと同期

PCのASCII「1」を受信して、RP2040のD2（GPIO28）がHIGHとなる。PチャネルMOSFET Q1がLEDとフォトカプラを同時に消灯するため、LEDの光出力とADC TIPの電気出力はLOWに変化する。100 ms後にD2をLOWへ戻してLEDとADCをHIGHへ復帰させる。

```text
                    <-------- 100 ms -------->
USB RX '1'          |
MCU D2         LOW  | HIGH                    | LOW
LED 光         ON   | OFF                     | ON
ADC TIP        HIGH | LOW                     | HIGH
```

USB CDCの受信遅延はホストOSに依存する。同期に用いるのはPC側送信時刻ではなく、同一デバイスで生成した光と電気の立下り（または復帰立上り）である。実際のLED応答、光結合器のスイッチング、ADCサンプリング、カメラ露光時間に由来する遅延・ジッタの計測が必要。机上の負荷掃引は[load_sweep.csv](validation/load_sweep.csv)に収録し、実測値と混同しない。Shimmerのサンプリング周期が同期の時間分解能を制約する。

## 3. 電気設計と安全

- VBUSからMurata **NXE1S0505MC-R7**を使用した機能絶縁電源を供給。入力側C1・C2・L1、出力側C3、R4・R5の負荷、TPS70925DBVRによる2.5 Vレギュレーション。信号はLTV-817S-TA1-B（U2）のフォトカプラを通過する。
- R7=1 kΩの直列抵抗、D2とU4のクランプ回路により、低電圧ADCへの駆動を意図した。正常な短絡時の名目上限は2.55 V/1 kΩ=2.55 mA（抵抗−1%で約2.58 mA）。これは正常な2.5 Vレギュレータ動作を仮定した机上値で、単一故障時の安全保証ではない。
- ADCのDC入力インピーダンスはShimmer公開資料では確定できていない。実機入力負荷を測定し、0–3 Vの許容範囲を超えないことを確認する。10/20/100 kΩなどの負荷モデルによる机上評価を実施。
- USB側GNDとISO_GNDを直結しない。銅箔の機能絶縁境界は4.08 mm以上（接続パッド外形による保守評価）。沿面距離・絶縁耐圧・漏れ電流・医療安全規格に関する認証は行っていない。
- **電極等を人体に接続したShimmer、Shimmer充電/USBドック接続中、未確認の端子に接続しない。** 本製品は研究用の専用オフボディ記録ユニット用。3極TRS、ステレオ分岐、Ring線の回路・GNDへの接続は禁止。通電中の抜き差しは禁止。

### 専用ケーブル

|接点|配線|
|---|---|
|TIP|J2-1（TRIGGER_TIP）→ 対象ADC|
|Ring 1|J2-3（R1 NC，独立した捨てパッド）|
|Ring 2|J2-4（R2 NC，独立した捨てパッド）|
|Sleeve|J2-2（ISO_GND）|

Shimmer3の拡張端子（Proto3 J5）とShimmer3RのJ3を混同しない。Shimmer3Rの場合 J3 TIP=Int A3、Ring1=Int A2、Ring2=PV_SW、Sleeve=GND。機種/モジュール/端子位置・入力モードを公式資料と実機で特定する。Shimmer3RのJ2はI2C等の用途があるので使用しない。REGSW/PV_SWへの接続を避ける。Shimmer3/3RのADCチャンネルはログ側で対応を確認する。出力用J2は4つのPTH（穴径0.9 mm，銅箔幅2.2 mm）。TIPは角パッド，ISO_GNDは丸パッド，端子間3.2 mm。R1 NC/R2 NCは後列に配置し，それぞれ配線・ビア・GNDベタに接続しない独立した銅箔島（局所銅箔クリアランス1 mm）とした。Ring2は機種によって給電用接点に接続され得るため，両捨てパッドを電気的に独立させたままにする。

4極プラグ・片端バラ線ケーブル（例：[Bitstrong BS-DCCPT-AUX-354P-1M](https://www.bitstrong.co.jp/store/bs-dccpt-aux-354p-1m/)，公称外径3.5 mm，28 AWG）を使用。線色では判定せず，テスターで各接点を照合する。Ring 1/2はそれぞれ対応するR1 NC/R2 NCへはんだ付けする。無通電で各捨てパッドが他の全パッドとUSB GNDから非導通であることを確認後，上面・下面の露出した接合部を個別に電子部品用中性硬化シリコーン等で絶縁する。下面の絶縁材を含む総突出は0.6 mm以内を目標にし，実物の床隙間（公称1.2 mm）を確認する。捨てパッドは絶縁・線の保持用であり，ケーブル引張荷重は外皮固定部で受ける。両機器の電源OFFで接続、Shimmerを先に起動・記録、トリガUSB給電、終了時はトリガUSBを先に外し、Shimmer停止、両方OFFを確認してからプラグを抜く。供給電圧の立上り/立下り、接触順序の検証も必要。

## 4. 製造と組み立て

<img src="docs/images/exploded_assembly.png" width="80%" alt="Exploded CAD">

1. Gerber ZIPで基板を製造する。FR-4、2層、1.6 mm、1 oz、Green、白シルク、Tented、鉛フリーHASLを推奨。基板にキャステレーション加工は不要（XIAO本体がキャステレーション）。
2. BOM/CPLに基づく片面PCBA。A1 XIAO、D1 5 mm LED、U1絶縁電源、L1 15 µHを手実装。U3 TPS70925DBVRも見積時欠品のため手実装。現行見積における欠品は[見積記録](docs/quote.md)参照。各型番のピン配列と基板パッド、極性、GerberとCPLの位置/角度を発注時に確認する。
3. XIAOの14端子はピンヘッダ/ソケットを使わず、フラックスを使用して直接実装。対角2箇所で位置決めし、全14端子をはんだ付け。裏面端子は未使用。LEDのリード長と絶縁、向き・突出高さを筐体に合わせる。
4. 無通電で抵抗・極性・短絡、USB側と絶縁側のGNDの分離を確認する。Shimmer未接続で電源とLED・ADC TIPの波形を測定する。
5. 下記PLA筐体印刷。基板を固定する前に，ケーブル外皮の長さを合わせ，4線の先端2.5～3 mmを剥いて予備はんだ付けする。基板上面から通して下面で接合し，下面の突出を0.6 mm以内に切る（床との名目隙間1.2 mm）。各捨てパッドの非導通を確認し，両面の接合部を個別に絶縁する。位置決めピンに載せ，外皮を固定してはんだ接合部に引張力を伝えない。LEDを蓋の保持カラーに合わせ、蓋を4箇所で嵌合する。

<img src="docs/images/wire_detail.png" width="80%" alt="Direct-wire solder pads and reinforced cable anchor CAD">

<img src="docs/images/parking_pads.png" width="60%" alt="4 solder pads, independent R1 and R2 NC parking pads">

※配線色は説明用。実ケーブルの信号割当は導通測定で確認する。

### PLA印刷・ケーブル固定

- [print_ready](mechanical/print_ready/)内のSTLは造形向き調整済み。底板は底面、蓋は外面をプレートに向ける。PLA標準プロファイル、0.4 mmノズル、0.2 mm積層、3周壁、15%充填、サポートなしから試す。実プリンタで温度・冷却を調整し、爪と隙間の目詰まりを確認。
- 最初にnominalの嵌合クーポン底・蓋を造形し、概ね10回開閉して白化、割れ、保持を確認。loose/tightも用意。底板一体型の爪は外向きにたわむ。樹脂ピックで自由端の浅い逃げを使い、片端を少し浮かせてから反対端を解放。こじり過ぎない。
- 固定台座は根元最大21 mm、厚さ5.35 mm、両側2.4 mmの補強ウェブ。幅約2.5 mmの結束バンドを貫通穴に通し、底面の凹みに収め、外皮の上で締める。モデルのジャケット径はケーブル公称3.5 mmであり，実被覆径は計測が必要。現物の径と締結を確認し、細い場合は薄い弾性スリーブを検討。裸線を結束しない。余りを上面で切り、内部のはんだパッドまで約9～12 mmの配線経路にたるみを残す。
- 固定部評価片のSTLを用い、無通電・非装着の試験治具に固定し、ばねばかりで10 Nの軸方向荷重を10秒×10回。滑り、白化、割れ、緩みを評価。根元の単純な公称応力推定は約0.70 MPaであり、積層強度や局所応力、バンド滑りは未評価。高温放置を避ける。

## 5. ファームウェア・PC側利用

公開版はファームウェアソースのみを提供する。PlatformIO CLIからビルドし、XIAO RP2040をBOOTSELモードにして、生成されたfirmware.uf2をRPI-RP2へコピーする。Seeed boardプラットフォームは検証したコミットへ固定。

```sh
pio run -d firmware
python -m pip install pyserial
python host/trigger.py COM5
```

`COM5`は例。対象XIAOであることを確認して指定。既存ホストスクリプトは115200でASCII「1」を送るだけでよい。連続送信は150 ms以上の間隔を取る。サンプルスクリプトはデフォルト1回のみ。

## 6. 検証状況

|項目|状況|
|---|---|
|KiCad DRC|0違反 / 0未接続 / 0 footprint問題|
|電気接続|Rev B2 PCBと回路図の56端子・14ネット一致。旧基板からDNP代替ジャック2接続のみ削除し，R1/R2未接続島各1を追加。両面のベタ・配線から1 mmの離隔を検証。|
|ファームウェア|実ビルド成功、100ms/40ms/整数ラップ等の状態機械試験成功|
|CAD干渉|PCB、部品、XIAO、蓋、底板、ケーブル、バンド、内部ワイヤのモデル干渉0|
|スナップ解放|4爪×11段階の簡易CAD並進チェック干渉0（非線形FEMではない）|
|STL|9ファイルすべて閉ソリッド、CuraEngine 0.4/0.2 mmでサポートなしスライス成功|
|実機|未製作。電気・波形・同期ジッタ・絶縁・嵌合・引張り・長期耐久の確認が必要|

本番使用前にShimmer未接続でダミー負荷・差動/絶縁プローブ・LEDフォトダイオードによる両出力計測。その後、専用オフボディShimmerでADCの電圧と同期時刻を比較し、繰り返し試行の遅延とジッタを評価する。

## 7. 参照資料・権利

- [Shimmer3 Proto3](https://www.shimmersensing.com/support/documentation/shimmer3/hardware/proto3/) / [Shimmer3 user manual](https://www.shimmersensing.com/support/documentation/shimmer3/user-manual/) / [External synchronization](https://shimmersensing.com/wp-content/uploads/2022/11/Sync_Shimmer_with_External_System_rev.B.pdf)
- [旧トリガプロトコル実装](https://github.com/MonicaPH/SimpleArduinoHardwareTrigger/blob/main/triggering.ino)
- [Seeed XIAO RP2040](https://wiki.seeedstudio.com/XIAO-RP2040/) / [メーカー3Dモデル](https://files.seeedstudio.com/wiki/XIAO-RP2040/res/seeed-studio-xiao-rp2040-3d-model.zip) / [公式KiCad footprint library](https://github.com/Seeed-Studio/OPL_Kicad_Library)
- [Murata NXE1](https://www.murata.com/products/productdata/8807031865374/kdc-nxe1.pdf) / [TI TPS709](https://www.ti.com/lit/ds/symlink/tps709.pdf) / [TLV431](https://www.ti.com/lit/ds/symlink/tlv431.pdf)
- [KiCad Libraries license](https://www.kicad.org/libraries/license/)

本リポジトリは非公式研究用の公開設計である。独自ハードウェアはCERN-OHL-P-2.0，独自ファームウェア／ホストソフトはMIT，文書・独自レンダーはCC BY 4.0。詳細は[LICENSE.md](LICENSE.md)を参照。第三者のKiCadフットプリント等は元のライセンスに従う（[THIRD_PARTY.md](THIRD_PARTY.md)）。ShimmerはShimmer Researchの製品名であり，本試作機のメーカー認証を意味しない。

## English summary

USB-triggered optical/electrical synchronization accessory for a dedicated off-body Shimmer recording unit. The same ASCII byte `1` creates a 100 ms LED-off and ADC-low interval. Current configuration: direct-wire PCB (direct-solder XIAO RP2040) + 0.4 mm nozzle PLA snap-fit enclosure with reinforced cable strain relief. The four TRRS cable leads are soldered directly to the PCB: TIP/Sleeve are connected, Ring1/2 have separate isolated parking pads. CAD, PCB DRC, firmware build and slicing checks are complete; no physical validation or safety certification. See the Japanese documentation and BOM/STEP/STL links above. Do not connect to human-attached instrumentation.




