# Quy tắc Thiết kế Màn chơi & Nghệ thuật Cài cắm Manh mối Gián tiếp
## Level Design Rules & Subtle Forensic Narrative Guidelines

> **Thẩm quyền (Authority)**: Bộ quy chuẩn bắt buộc về thiết kế cốt truyện bắt ghen trào phúng, xây dựng câu đố gián tiếp không lộ liễu, và phân bổ manh mối cho game *Bắt được Tiểu tam* (Jealous Wife Detective Game).

---

**Quy trình tạo nội dung**: [Truyện trước ứng dụng](story-first-design.md) là SSOT cho hồ sơ người chồng (`husband-profile.md`), kịch bản tương tác dòng thời gian và sơ đồ Mermaid (`level-XX-storyboard.md`), ánh xạ dấu vết pháp y (`level-XX.md`) và dữ liệu thoại (`level-XX-phone-data.md`).

## 1. Nguyên tắc Cốt lõi: Bằng chứng Gián tiếp (Subtle Clues Invariant - Zero Obvious Spoilers)

> [!CAUTION]
> **CẤM TUYỆT ĐỐI MANH MỐI LỘ LIỄU (ANTI-OBVIOUSNESS RULE)**:
> Người chơi đóng vai thám tử suy luận. Nếu đọc tin nhắn hay thông báo mà thấy ngay câu trả lời thì trò chơi mất hoàn toàn tính hấp dẫn. Các dữ liệu mẫu trước đây (ví dụ: tin nhắn tự nhận *"vợ có kiểm tra máy không"*, *"váy ren đỏ mua trên mua sắm"*, thông báo ngân hàng *"chuyển 15tr tiền tiêu vặt cho bé"*, hay ghi chú *"Mã PIN là 2026"*) là **phản mẫu (anti-pattern) nghiêm trọng** và bị nghiêm cấm trong các màn chơi chính thức!
> 
> **Mọi màn, kể cả Màn 1**: manh mối phải gián tiếp. Giảm khó bằng chuỗi ngắn hơn, ít phép đối chiếu và gợi ý nguồn; không bằng thoại tự khai quan hệ hoặc thông báo nêu đáp án.

### 1.1. Quy tắc "Show, Don't Tell" (Gợi mở thay vì nói thẳng)
- **Không bao giờ dùng thoại trần thuật lộ liễu**:
  - ❌ **Cấm**: *"Tối nay vợ có kiểm tra máy không anh?"*, *"Chiếc váy ren đỏ hôm trước anh mua đẹp lắm á"*, *"Tháng này anh gửi tiêu vặt rồi nhé bé cưng"*.
  - ✅ **Chuẩn**: Nhân vật trò chuyện tự nhiên, dùng tiếng lóng, tiếng lóng công sở, hoặc ẩn ý đời thường:
    - Đối chiếu tiêu chí lời thoại và dấu vết tại [phương pháp, mục 3](story-first-design.md#3-kết-nối-rất-tinh-tế-nhưng-có-thể-kiểm-chứng).
- **Phép thử đọc độc lập cho luồng vỏ bọc**: Đọc riêng luồng chat của vỏ bọc, nó phải trông như hội thoại bình thường của đúng nhân vật được ngụy trang (đồng nghiệp bàn việc, thợ hẹn lịch...). Cấm emoji tình cảm (🥹 😔 ❤️), ẩn ý ái muội, chi tiết tả không gian hẹn hò (như "tầng 2 cho yên tĩnh"). Mỗi chỗ lỡ lời chỉ có nghĩa khi đối chiếu với bản ghi ở app khác (ví dụ "tròn 1 tháng" chỉ rõ nghĩa khi thấy thiệp "15/09 - 15/10").

### 1.2. Quy tắc Thông báo Mồi nhử (Notification Hook Invariant)
- **Thông báo đẩy (Notification Toast) chỉ được tạo điểm khả nghi / kích thích tò mò, KHÔNG BAO GIỜ được tiết lộ chân tướng hoặc số tiền / nội dung nhạy cảm**:
  - ❌ **Cấm**: Thông báo hiển thị *"Chuyển thành công 15.000.000 đ cho Tran Thu Trang. Lời nhắn: Tien tieu vat thang nay cho be"*.
  - ✅ **Chuẩn**: Thông báo giữ nguyên sự mơ hồ:
    - `banking • Biến động số dư`: *"Biến động số dư: -15.000.000 đ. Nhấn để xem chi tiết giao dịch."* (Buộc người chơi phải mở `banking` để điều tra người nhận).
    - `internet-messaging • Vừa xong`: *"Người liên hệ: Mai mình gửi lại nhé."* (Cần đọc ngữ cảnh trước đó để biết đang nhắc tới việc gì).
- **Luồng manh mối không đứng đầu danh sách**: Tin khởi phát thường là tin mới nhất, nên đặt thêm hoạt động đời thường sau nó và trước giờ kiểm tra máy (nhóm tắt thông báo, tin dịch vụ) để luồng manh mối không nằm trên cùng hộp thư. Không gắn số chưa đọc, ghim hay màu nổi bật cho luồng manh mối.

### 1.3. Mô hình "Tam giác Bằng chứng Gián tiếp" (Cross-App Forensic Triangle)
Một kết luận bắt ghen chuẩn mực bắt buộc phải được ghép từ **ít nhất 3 mảnh ghép gián tiếp** phân bổ ở các ứng dụng khác nhau:

Chọn nguồn theo [phương pháp truyện trước ứng dụng](story-first-design.md#3-kết-nối-rất-tinh-tế-nhưng-có-thể-kiểm-chứng), không gán sẵn hành vi cho một app hoặc mặc định ngân hàng là bằng chứng chốt hạ.

### 1.4. Quy tắc Ẩn mã PIN & Mật khẩu (Natural Breadcrumb Clues)
- ❌ **Cấm**: Ghi chú ghi thẳng *"Mã PIN thư mục ảnh ẩn: 2026"* hoặc *"Pass là ngày 1310"*.
- ✅ **Chuẩn**: Mã PIN phải là dữ liệu thực tế gắn liền với thói quen của người chồng:
  - Một ghi chú nhắc việc: *"Lịch phỏng vấn kỷ niệm ngày vào công ty (15/09)"* -> Mã PIN là `1509`.
  - Một bức ảnh chụp thẻ tập gym / thẻ cư dân có in số phòng `0412` -> Mã PIN là `0412`.
  - Một email xác nhận chuyến bay mã hiệu `VN-8291` -> Mã PIN là `8291`.

### 1.5. Khử lộ liễu trong Dữ liệu Pháp y (Decoupled Forensic Data)
- Trong các danh sách giao dịch ngân hàng hoặc hóa đơn thương mại, **không hiển thị nhãn lộ liễu** kiểu `"suspectName": "Hương Đồng Nghiệp"`.
- Ngân hàng chỉ hiển thị tên tài khoản pháp lý (ví dụ: `Nguyen Thi Thu Huong`). Người chơi phải tự đối chiếu với danh bạ, email, hoặc kênh chat công ty để nhận ra đây chính là "Hương Đồng Nghiệp".

### 1.6. Đồ thị Tri thức, Chứng cứ & Bóc trần Danh tính (`knowledgeGraph`)
Hành vi trong game (nối thẻ, bắc cầu, thông báo, màu dây) thuộc US-015 và US-016 trong `.agent-artifacts/requirements/output/epic-03-wife-notebook-verdict-social-sharing/`. Định nghĩa thuật ngữ thuộc `.agent-artifacts/project-knowledge-base/glossary/investigation-glossary.md`. Không chép lại ở hồ sơ màn.

- **Đơn vị**: thẻ -> dây -> chứng cứ. Game chấm chứng cứ, không đếm dây.
- **`edges[]` chỉ chứa dây đúng**, mỗi dây thuộc **đúng một** câu hỏi (`beatId`). Không còn cờ smoking gun.
- **`evidence[]`**: mỗi dòng có `beatId`, `strength` (`undeniable` | `deniable`) và `proofs`. Mỗi proof là một tập thẻ (node) phải nằm chung nhóm; nhiều proof nghĩa là chỉ cần một (OR). Khai `unmasksSuspectId` khi chứng cứ làm lộ tên thật.
- **Bắc cầu** chỉ qua dây đúng của cùng câu hỏi. Ba thẻ cần 2 dây và vẫn là 1 chứng cứ. Mọi proof phải nối được bằng `edges[]` của câu hỏi đó.
- **`combinedEvidence[]` (tùy chọn)**: 2 chứng cứ chối được, cùng câu hỏi, ghép thành không thể chối cãi. Hai chứng cứ này không cần nối với nhau.
- **Điểm chung nhìn thấy (Màn 1)**: mỗi câu hỏi có ít nhất một đường thắng mà hai thẻ cùng mang một chi tiết đọc được (số điện thoại, tên, món ăn, ngày kỷ niệm). Không bắt người chơi nhớ hay so giờ; so giờ chỉ là đường phụ, và chỉ được bắt buộc từ Màn 2. Màn 0 được miễn khi hướng dẫn chỉ tận thẻ. Điểm chung phải cần một bước nhận ra (ví dụ "cơm niêu" <-> `COM NIEU PHO CO`), không chép nguyên tên quán và giờ vào cả hai thẻ.
- **Mâu thuẫn không phải độ mạnh**: `contradicts_alibi` là kiểu quan hệ, bảng không đánh dấu; chứng cứ chứa nó vẫn có thể chối được.
- **Zero-spoiler alias**: vỏ bọc (ví dụ "Khoa BE") là `alias` (`isInitialDisguise: true`), không có dây thẳng tới `suspect`. Lộ tên thật chỉ khi người chơi chứng minh qua định danh khách quan (`bridge_id`: số đầy đủ, tên tài khoản pháp lý).
- **Mâu thuẫn ngoại phạm**: 2 bản ghi đối lập cùng mốc giờ (ví dụ tin 20:46 *"đang họp"* <-> quẹt thẻ quán ăn 20:48), nối bằng `contradicts_alibi`.

### 1.7. Quy tắc Nhất quán Danh bạ Hệ điều hành & Khẩu khí Vỏ bọc (Global Phonebook & Cross-App Disguise Consistency Invariant)
- **Hệ điều hành dùng chung danh bạ duy nhất (Single Unified Phonebook)**:
  - Trên điện thoại thực tế, `phone` (Danh bạ & Cuộc gọi), `messages` (SMS) và ứng dụng OTT của bên thứ ba (`internet-messaging` / Zola) **đều đồng bộ từ cùng một danh bạ hệ điều hành**.
  - **Không thể đặt tên alias khác nhau cho cùng một số điện thoại giữa các app**: Nếu số điện thoại `0988456234` được lưu trong Danh bạ là *"Anh Tuấn Thợ Điện"*, thì trong ứng dụng SMS và Zola số này BẮT BUỘC phải mang cùng một tên hiển thị *"Anh Tuấn Thợ Điện"*.
  - **Luồng SMS theo liên hệ là tùy chọn**: Liên hệ trong danh bạ có thể không có luồng SMS (để trống). Ghi rõ trong `level-XX-phone-data.md` liên hệ nào có luồng SMS để dev không tự thêm hoặc xóa.
  - **Liên kết đồ thị thống nhất (Unified Alias Mapping)**: Bất kỳ bản ghi nào (SMS, Zola chat, Nhật ký cuộc gọi) xuất phát từ cùng một số điện thoại được ngụy trang đều đại diện cho cùng một vỏ bọc (`node_alias_tuan`), và việc người chơi ghim vỏ bọc từ SMS hay Zola đều có giá trị tương đương khi nối tới cầu nối số điện thoại (`BridgeNode`).
- **Mỗi liên hệ một app chat (áp dụng cho mọi màn)**:
  - Một liên hệ trong danh bạ chỉ nhắn ở một app: `internet-messaging` (Zola) hoặc `messages` (Tin nhắn), không chia hai bên và không đổi app giữa các màn.
  - Mặc định người quen nhắn trên Zola. Khi cốt truyện cần, được dùng Tin nhắn cho liên hệ đó.
  - Số thứ hai hoặc vỏ bọc lưu thành liên hệ riêng tính là một liên hệ riêng.
- **Ảnh, video trong chat cũng nằm ở app Ảnh (áp dụng cho mọi màn)**: Ảnh, video gửi hoặc nhận trong app nhắn tin phải có ở `photos`; ghim từ bên nào cũng là cùng một chứng cứ. Khi thiết kế manh mối ảnh, tính cả hai đường tìm.
- **Nhất quán Khẩu khí & Persona của Vỏ bọc (Disguise Persona Alignment)**:
  - Khi người chồng cố tình lưu tên bồ nhí thành một vỏ bọc (ví dụ: "Khoa BE" cho một người tình nữ), nếu người đó nhắn tin qua SMS hay Zola, nội dung tin nhắn và văn phong trao đổi phải phản ánh chân thực nhân vật thực sự đằng sau (hoặc giải thích được logic tại sao có tin nhắn đó). Tuyệt đối không để xảy ra lỗi tự mâu thuẫn đại từ trong cùng một câu (ví dụ: gọi đối phương là `"Anh Tuấn ơi"` nhưng lại xưng `"giúp anh nhé"`).

---

## 2. Nguyên tắc Sử dụng Tên Ứng dụng Chuẩn (Generic App Names Only - No Branded Parody Names)

> [!IMPORTANT]
> **LUÔN DÙNG TÊN ỨNG DỤNG GENERIC ĐÃ ĐỊNH NGHĨA TRONG WORKSPACE**:
> Tuyệt đối cấm sử dụng các tên thương hiệu parody (như Zola, VietPay, Shopoo, Grap, NetSurf, GeeMail, InkedLin, Tim) làm App ID.
> Toàn bộ tài liệu kịch bản, hồ sơ phân bổ, và mã khóa bắt buộc sử dụng **danh mục tên chuẩn (Generic App Names)** từ thư mục `.agent-artifacts/project-knowledge-base/solution-context/apps/`:

| App ID | Tên Ứng dụng Chuẩn | Loại Ứng dụng | Mục đích Pháp y Chính |
|---|---|---|---|
| `internet-messaging` | `internet-messaging` | Nhắn tin trực tuyến | Thoại mập mờ, tin nhắn tự xóa, gửi vị trí |
| `banking` | `banking` | Ngân hàng & Ví điện tử | Lịch sử chuyển tiền 1k, quỹ đen, tiền sinh hoạt |
| `ecommerce` | `ecommerce` | Mua sắm trực tuyến | Đơn hàng quà tặng, lệch kích cỡ (size S vs M/L) |
| `phone` | `phone` | Điện thoại | Nhật ký cuộc gọi, số liên hệ, danh bạ |
| `messages` | `messages` | SMS | Tin nhắn cá nhân, thông báo dịch vụ |
| `ride-hailing` | `ride-hailing` | Đặt xe & Giao đồ ăn | Điểm đến chuyến xe đêm, giao trà sữa khác lạ |
| `web-browser` | `web-browser` | Trình duyệt web | Lịch sử tìm kiếm đáng ngờ, tab ẩn danh |
| `photos` | `photos` | Thư viện ảnh | Thư mục ẩn, phản chiếu gương/kính, ảnh xe |
| `personal-notes` | `personal-notes` | Ghi chú cá nhân | Lịch trình mâu thuẫn, ghi nhớ ngày kỷ niệm |
| `email` | `email` | Hộp thư điện tử | Vé máy bay 2 người, xác nhận đặt phòng |
| `professional-network` | `professional-network` | Mạng việc làm | Tin nhắn tuyển dụng tán tỉnh, kỷ niệm công ty |
| `team-collaboration` | `team-collaboration` | Kênh làm việc nhóm | Trạng thái DND nửa đêm, kênh chat nội bộ |

---

## 3. Tiêu chuẩn Kịch bản Đậm chất Việt Nam, Chuẩn Xưng hô & Khẩu Khí Theo Persona

Tất cả các câu chuyện, tình huống và văn phong phải bám sát đời sống văn hóa mạng xã hội Việt Nam và **phù hợp tuyệt đối với nhân khẩu học (độ tuổi, giới tính, nghề nghiệp, thứ bậc quan hệ) của từng nhân vật**:

### 3.1. Chất liệu Cốt truyện Việt Nam, Mỏ neo Người Vợ & Lộ trình Tiến hóa
- Trào lưu *Tâm sự Eva*, hội nhóm *Vén khéo*, văn hóa công sở Việt Nam.
- **Tái sử dụng Hồ sơ Chồng, Mỏ neo Người Vợ & Nhân vật Cố định (`husband-profile.md`)**:
  - Mỗi người chồng có một hồ sơ `husband-profile.md` kèm ảnh đại diện gốc dùng chung cho cả 3 màn (`level-01`, `level-02`, `level-03`).
  - Các mỏ neo thực tế của người vợ (tuổi, size quần áo/giày dép, món ăn dị ứng, địa chỉ nhà chung, ngày kỷ niệm cưới) được định nghĩa trong `husband-profile.md` để người chơi có cơ sở khách quan phát hiện món quà/đơn hàng không dành cho vợ.
  - Dàn nhân vật cố định (Vợ, Mẹ ruột, Bạn thân, Sếp) giữ nguyên nhân khẩu học và cách xưng hô xuyên suốt các màn; chiêu trò che giấu của chồng nâng cấp dần từ Màn 1 đến Màn 3.
- Các chiêu trò ngụy trang điển hình:
  - Đặt tên danh bạ bồ nhí là thợ sửa chữa, sếp, tổng đài, đồng nghiệp. Vỏ bọc của thủ phạm phải là loại liên hệ nhạt, đại từ xưng hô tự nhiên với người thật phía sau (ví dụ đồng nghiệp nam trẻ "Khoa BE" xưng `em` - `anh` che cho người tình nữ). Không dùng meme ai cũng biết (như "Anh Tuấn Thợ Điện") làm vỏ bọc thủ phạm: người chơi đoán ra ngay. Meme chỉ dùng làm bẫy nghi ngờ vô tội.
  - Dùng lời nhắn chuyển khoản ngân hàng 1.000đ, 2.000đ để nhắn tin khi bị chặn.
  - Lập "Quỹ đen" trong ví con, tài khoản phụ ngân hàng.
  - Mượn cớ "đặt hàng hộ đồng nghiệp để áp mã Freeship Extra".
  - Lập tài khoản ảo trên diễn đàn, hội nhóm Sugar Baby / Sugar Daddy.

- **Giữ không khí hài, không gây tội lỗi**: Không dùng thai kỳ, con nhỏ, bệnh tật hay bạo lực để tạo kịch tính. Vợ luôn ở thế mạnh, nhất là ở phần kết: lời của vợ dí dỏm và dứt khoát, không van xin, không kể khổ. Bí mật của vợ, nếu có, là tin vui của chính cô ấy (ví dụ được thăng chức).

### 3.2. Quy tắc Xưng Hô Tiếng Việt Chuẩn Nhân Khẩu Học, Viết Tắt & Lối Sống Theo Persona
*Mọi tương tác tiếng Việt (tin nhắn chat, SMS, email, ghi chú, nội dung chuyển khoản) bắt buộc tuân thủ chuẩn xưng hô tiếng Việt tự nhiên dựa trên tuổi tác và vai vế giữa người chồng với người đối thoại:*

1. **Quy tắc Xưng hô Tiếng Việt Tự nhiên Theo Độ tuổi & Vai vế (`Standard Vietnamese Pronouns`)**:
   - **Với người lớn tuổi hơn chồng hoặc bậc bề trên**:
     - Nhắn với đồng nghiệp đàn anh/đàn chị, sếp lớn tuổi hơn, chị gái/anh trai, hoặc người làm dịch vụ lớn tuổi hơn: Chồng BẮT BUỘC tự xưng là `em` và gọi đối phương là `anh` / `chị` / `sếp`.
     - Nhắn với bố mẹ ruột / bố mẹ vợ: Chồng tự xưng `con`, gọi `mẹ` / `bố` / `ba` / `má`. Nhắn với cô chú bác lớn tuổi: Chồng tự xưng `cháu`, gọi `cô` / `chú` / `bác`.
   - **Với người nhỏ tuổi hơn chồng (vợ trẻ hơn, em gái ruột, đồng nghiệp trẻ, nhân viên dưới quyền, tiểu tam trẻ tuổi)**: Chồng tự xưng `anh`, gọi đối phương là `em` (hoặc tên/biệt danh thân mật).
   - **Với bạn bè ngang tuổi (bạn thân chí cốt)**: Xưng hô ngang hàng tự nhiên (`mày - tao`, `tôi - ông`, `mình - bạn`).
   - **Cấm mâu thuẫn đại từ trong câu**: Tuyệt đối không viết câu vừa gọi đối phương là `"Anh <Tên>"` hoặc `"Chị <Tên>"` mà người chồng lại tự xưng là `"anh"` (`"a"`).

2. **Quy tắc Bậc thang Viết tắt Tiếng Việt (Vietnamese Abbreviation Hierarchy)**:
   - **Gen Z / Sinh viên (20-25 tuổi)**: Sử dụng mật độ viết tắt và từ lóng cao (`ko`, `vs`, `ms`, `đc`, `j`, `zạ`, `e`, `a`, `c`, `trc`, `rùi`, `mik`, `lun`, `1 mik`, `vibe`, `chằm zn`, `đỉnh chóp`, `lag`, `update`, `shopee`).
   - **Millennial Trẻ / Dân Văn Phòng (26-35 tuổi, như Thịnh 31t)**: Dùng viết tắt đời thường, tự nhiên và chừng mực trong giao tiếp chat (`a/e`, `ko`, `vs`, `ms`, `đc`, `rùi`, `ng`, `hôm trc`, `cf`, `100k`, `shipper`, `highlight`, `sprint`, `deploy`, `fix bug`, `confirm`). Không dùng teencode trẻ con nhưng không cứng nhắc viết chữ đầy đủ như đơn từ hành chính.
   - **Giao tiếp Hành chính / Lễ tân / BQL**: Lịch sự công sở, chỉ viết tắt nhẹ (`a/e`, `rùi`, `ạ`, `team`).
   - **Thế hệ Cha Mẹ / Bậc Tiền Bối**: Tuyệt đối giữ chính tả chuẩn mực (`không`, `với`, `mới`, `được`), xưng hô kính cẩn, không bao giờ dùng từ viết tắt, teencode hay tiếng lóng mạng.

3. **Chồng Gen Z / Trẻ tuổi (20 - 25 tuổi)**:
   - **Văn phong & Khẩu khí Chat**: Thoải mái, phóng khoáng, dùng teencode và từ lóng mạng xã hội tự nhiên (*"vibe"*, *"chằm zn"*, *"keo lì"*, *"ét o ét"*, *"flex"*, *"overthinking"*, *"simp"*, viết tắt *"dc", "ko", "j", "rep"*).
   - **Thói quen Ứng dụng**: Săn sale 0đ, đặt trà sữa/cà phê muối, chuyển khoản kèm lời nhắn trêu đùa 1k-2k, ghi chú danh sách đi pub/chill.
4. **Chồng Millennial / Dân Văn Phòng - IT (26 - 35 tuổi, như Thịnh)**:
   - **Văn phong & Khẩu khí Chat**: Nửa đùa nửa thật, luôn miệng nịnh vợ để che giấu bí mật, dùng tiếng lóng công sở và thuật ngữ ngành (*"sprint"*, *"OT"*, *"fix bug"*, *"deploy"*, *"chốt task"*, *"feedback"*).
   - **Thói quen Ứng dụng**: Kiểm tra lương thưởng và quỹ đen, mua sắm áp mã giảm giá giao giờ hành chính, đặt xe đi làm, đọc tin công nghệ/thể thao.
5. **Chồng Trung Niên / Doanh Nhân / Gen X (36+ tuổi)**:
   - **Văn phong & Khẩu khí Chat**: Điềm đạm, kín kẽ, viết đúng chính tả, dùng câu từ lịch thiệp và từng trải (*"em đã dùng bữa chưa"*, *"cảm ơn em"*), rất ít khi viết tắt hay dùng icon nhí nhố.
   - **Thói quen Ứng dụng**: Chuyển khoản số tiền lớn chẵn chục triệu qua banking, đặt phòng khách sạn/vé máy bay qua Email, tìm kiếm bất động sản/chứng khoán, chơi golf/tennis.

### 3.3. Quy tắc Câu hỏi, Chứng cứ & Lời chối (`confrontationScript`)
*Mỗi màn khai bộ câu hỏi tại mục `3.4` của `level-XX.md`, giọng chồng bám persona. Cách game chấm: US-016.*

1. **Một câu hỏi, một ý**: không có hai câu cùng chứng minh một ý. Thứ tự: ai -> quan hệ/động cơ -> ở đâu (lời nói dối của chồng vỡ cuối cùng).
2. **Mỗi câu cần 1 chứng cứ không thể chối cãi** (số câu theo màn ở mục 4). Đường ghép 2 chứng cứ chối được là tùy chọn, không thay yêu cầu này.
3. **Thua và chơi lại**: đối chất hỏng thì người chơi chơi lại từ câu 1, không giới hạn số lần, không có game over. Mỗi lần hỏng trừ sao: 0 / 1 / từ 2 lần hỏng = 3 / 2 / 1 sao. Màn 0 không trừ sao.
4. **3 mức của mỗi câu** (dây chỉ có đỏ là chắc chắn, hoặc vàng là chưa đủ):
   - **Dây đỏ (chứng cứ quyết định)**: thẻ gồm câu mạnh (`wifeLine`) và 1 câu yếu (game giữ câu dài nhất). Câu mạnh qua.
   - **Đủ thẻ của proof `undeniable`, chưa nối đỏ**: thẻ gồm câu lửng (`unlinkedWifeLine`) và 2 câu yếu. Câu lửng QUA, chồng đáp `onTrue`, không mất gì.
   - **Chưa đủ thẻ**: thẻ gồm `unverifiedWifeLine` và 2 câu yếu. Mọi câu đều hỏng, chồng đáp `onFalse`.
   - **Đã nối chứng cứ chối được (dây vàng)**: câu chính vẫn hỏng. Câu "đã nối" (`deniedReplies[].wifeLine`, nếu có) thay `unverifiedWifeLine`. Chồng đáp `deniedReplies[].husbandLine`, nếu không có thì `unlinkedReply`. Câu có chứng cứ `deniable` phải có một trong hai. Cớ nhận phần đã chứng minh, không chối ngược, và gợi ý phần còn thiếu.
5. **Vợ chỉ nói điều có trong mọi proof có thể kích hoạt câu đó**:
   - `wifeLine`: chỉ dữ kiện chung của mọi proof `undeniable` của câu hỏi.
   - `combinedWifeLine` (bắt buộc nếu câu có ghép): chỉ dữ kiện có trong cả hai chứng cứ ghép.
   - `unlinkedWifeLine` (câu lửng): không lộ mối nối giữa các manh mối, nhưng không yếu như câu yếu.
   - Câu yếu: đi hướng khác câu chính.
   - Mọi lựa chọn trong một câu hỏi dài gần bằng nhau.
   - `unverifiedWifeLine`: câu hỏi sơ hở, chỉ bám chi tiết người chơi chắc chắn đã thấy (thông báo khởi phát, danh bạ vỏ bọc, kết quả câu trước). Không nhắc dữ kiện chưa nối, không nêu tên thật.
6. **Nhất quán lời cãi**: `onFalse` (`smug`) phản bác trực tiếp `unverifiedWifeLine` và khớp điều chồng đã nhận ở câu trước. `onTrue` là `nervous` ở câu giữa, `broken` ở câu cuối. `wifeLine` đánh tiếp từ lời cãi trước, không lặp tiền đề đã bị né.
7. **Cấu trúc slot và ngôn ngữ**:
   - `opening`: đúng 1 lựa chọn, chồng trả lời `confident`.
   - Mỗi `beat`: đúng 1 lựa chọn `isLead: true` và 2 câu yếu `isWeak: true` (chỉ có `onFalse`); `slot` (`up`, `left`, `right`, `down`) không trùng giữa các thẻ hiện cùng lúc.
   - Đúng nghi phạm: không có câu bẫy về người khác.
   - Sai nghi phạm: 1 thẻ riêng về người bị cáo buộc (lựa chọn không `isLead` có `aboutSuspectId`), chọn là thua ngay. Nghi phạm không có thẻ riêng dùng `wrongSuspect` (bắt buộc khai).
   - `ending`: phán quyết `outcome: "divorce" | "forgive"`. Bí mật của vợ (nếu có) chỉ nói ở bước này.
   - Vợ xưng hô `em` - `anh`, kể cả khi giận; riêng câu `opening` và `ending` được xưng `tôi` để đẩy cao trào; dùng `{{husband.shortName}}`; **cấm em-dash / en-dash (`U+2014` / `U+2013`)** trong mọi lời thoại.
8. **Lời thưởng** (`bonusReply`, tùy chọn, tối đa 1 mỗi màn): thay `wifeLine` và `onTrue` khi bảng có thêm một dây "à, ra thế" (`edgeId`).
9. **Ngân sách giọng đọc**: mỗi câu hỏi có 3 câu chính của vợ (`unverifiedWifeLine`, `unlinkedWifeLine`, `wifeLine`), 2 câu yếu và phản ứng của chồng cho từng câu. `combinedWifeLine`, `deniedReplies`, `unlinkedReply` và `bonusReply` chỉ viết khi cần. Duyệt chữ xong mới thu âm.
10. **Giọng hài**: đọc `.agent-artifacts/requirements/stories/humor-style-guide.md` trong repo game trước khi viết thoại; được chép trực tiếp câu trong đó. Viết như vợ chồng nói hằng ngày, không sến, không chơi chữ lãng mạn.

---

## 4. Thang Phân bậc Độ khó & Cấu hình Ứng dụng

| Thông số | Màn 1 (Khởi động / Nhận diện) | Màn 2 (Trung cấp / Chuỗi đa ứng dụng) | Màn 3 (Cao cấp / Pháp y chuyên sâu) |
|---|---|---|---|
| **Mục tiêu suy luận** | Làm quen vòng lặp ghim & đối chất | Ghép nối 2-3 ứng dụng, giải 1 mã khóa PIN | Đối chiếu mốc thời gian, ảnh phản chiếu, 2 mã khóa |
| **Số app có manh mối** | 3-4 apps | 5-6 apps | 8-11 apps |
| **App mở** | Theo [nối tiếp](#8-điện-thoại-nối-tiếp-giữa-các-màn): chỉ tăng | Chỉ tăng | Chỉ tăng |
| **Số mã khóa (Lock Challenges)** | **0 locks** | **1 lock** (PIN App hoặc Chat ẩn) | **2 locks** (PIN App + Thư mục ẩn / Két tiền) |
| **Số câu hỏi** | **3** | **3** | **3** |
| **Thời gian giải án trung bình**| 3-5 phút | 5-8 phút | 8-12 phút |
| **Đặc điểm manh mối** | Manh mối gián tiếp, chuỗi ngắn và gợi ý nguồn rõ | Mã khóa từ ngày kỷ niệm, lịch sử di chuyển (100% gián tiếp) | Phản chiếu gương/kính, hóa đơn ẩn trong spam (100% gián tiếp) |


Màn 0 (hướng dẫn): **2** câu hỏi, 4 thẻ chính (2 thẻ mỗi câu), hỏng không trừ sao.

---

## 5. Quy tắc Thiết kế Khóa Giải đố (Lock Challenges)

1. **Nguyên tắc Phân tách Nguồn (Source Separation Invariant)**:
   - Manh mối giải mã PIN bắt buộc phải nằm ở ứng dụng KHÁC với ứng dụng bị khóa (`clueSourceApp !== targetId`).
   - Ví dụ: Khóa `banking` bằng PIN -> Gợi ý nằm trong `internet-messaging` (`clueSourceApp: "internet-messaging"`).
2. **Định dạng Chuẩn mực**:
   - Mã PIN số bắt buộc đúng 4 chữ số (ví dụ: `1509`, `0412`, `8291`).
   - Câu hỏi bảo mật phải có đáp án đơn nghĩa, không thể đoán mò.
3. **Chơi Đẹp (Fair Play)**:
   - Câu hỏi gợi ý phải cung cấp manh mối định hướng rõ ràng (ví dụ: *"Gợi ý: Ngày kỷ niệm gia nhập công ty"* -> người chơi biết tìm trong `professional-network` hoặc `personal-notes`).

---

## 6. Quy tắc Bẫy Nghi phạm Vô tội (Fair-Play Red Herrings)

1. **Tính Nhất quán về Tâm lý**:
   - Bẫy nghi ngờ phải xuất phát từ hành vi giấu diếm thật nhưng có lý do vô tội hoặc bất ngờ:
     - Chồng lén chuyển tiền hàng tháng vào quỹ bí mật -> Thực chất là tiết kiệm mua nhẫn kim cương kỷ niệm ngày cưới cho vợ (`CLUE-BANK-04`).
     - Chồng đặt mua robot hút bụi giao về nhà mẹ đẻ -> Mua quà mừng thọ mẹ (`CLUE-POSH-03`).
2. **Khoảnh khắc trông có tội**: Mỗi bẫy nghi ngờ có ít nhất một bản ghi trông đáng ngờ trong cùng khung giờ vụ án (tin nhắn "e đợi a nãy giờ", chuyển khoản lúc tối, bản xem trước bị cắt, đơn quà người nhận nữ) và một bản ghi giải oan đọc được trước đối chất, ở luồng hoặc app khác. Nội dung chuyển khoản do chồng gõ giữ chung chung ("CK", "Coc") để người chơi phải đọc chat.
3. **Lời Roasting Khi Vợ Ghen Nhầm (`overJealousRoast`)**:
   - Khi người chơi cáo buộc nhầm người vô tội, trò chơi phải đưa ra câu chọc quê hài hước, phản ánh sự xấu hổ của người vợ vì ghen bóng ghen gió.

---

## 7. Quy trình Tự động Đồng bộ Danh mục Manh mối

Mỗi manh mối mới bắt buộc phải được đăng ký qua công cụ đồng bộ:
```bash
python -B .agents/skills/level-designer/scripts/sync_clues.py add \
  --id "CLUE-<APP>-XX" \
  --app "<appId>" \
  --title "<Tiêu đề ngắn>" \
  --desc "<Mô tả manh mối gián tiếp>" \
  --type "<Phân loại>" \
  --truth "<Cheating | Innocent | Sugar>" \
  --difficulty "<Easy | Medium | Hard>" \
  --component "<Tên component>" \
  --ac "<Tiêu chí pháp y>"
```
Và kiểm tra hợp lệ bộ hồ sơ cốt truyện (kiểm tra cả `husband-profile.md`, `level-XX-storyboard.md` và `level-XX.md`) bằng:
```bash
python -B .agents/skills/level-designer/scripts/sync_clues.py verify-spec "<đường_dẫn_file_spec>.md"
```

---

## 8. Điện thoại nối tiếp giữa các màn

*Áp dụng cho mọi người chồng và mọi vụ án. Đây là SSOT; mẫu và hồ sơ màn chỉ liên kết, không chép lại.*

Người viết không chép điện thoại cũ. Mỗi màn khai 3 phần, game tự ghép: **điện thoại màn này = điện thoại màn trước + phần thêm + phần đổi**.

| Phần | Nội dung | Dữ liệu |
|---|---|---|
| **Nối từ màn nào** | Màn đứng trước, hoặc "bắt đầu mới" (vụ án không có màn trước) | `previous` |
| **Phần thêm** | Bản ghi mới; tin mới trong chat cũ tự nối vào cuối chat đó | dữ liệu của màn |
| **Phần đổi** | Bản ghi cũ bị xóa hoặc sửa (ví dụ đổi tên). Bắt buộc ghi lý do | `changes.json`: `remove` / `update` + `reason` |

Mỗi người chồng có một chuỗi màn riêng, hai chuỗi không lẫn dữ liệu.

### 8.1. Quy tắc cho mọi màn

1. Màn sau giữ toàn bộ nội dung màn trước ở mọi app. Nội dung mới nằm trên cùng theo thời gian.
2. Nội dung chỉ mất hoặc đổi tên khi truyện có lý do, ghi ở phần đổi.
3. Chứng cứ cũ không tính cho câu hỏi mới, trừ khi màn đó khai báo dùng lại. Chỉ khi cố ý dùng lại manh mối cũ, đặt `reusesEarlierRecord: true` trên node của đồ thị.
4. App đã mở thì không khóa lại. Mỗi màn chỉ mở thêm. Khóa giải đố (mục 5) không phải là đóng app.
5. Một người giữ một mã trong mọi màn của cùng người chồng.
6. Bản ghi mới phải có ngày sau màn trước. Nếu ngày cũ hơn, ghi `backdatedReason` trên bản ghi: lý do trước đó người chơi không thấy.
7. Màn sau coi như vợ đã tha thứ ở màn trước.
8. Tin cũ được tính là đã đọc. Chỉ nội dung mới có dấu chưa đọc.
9. Màn sau phải tiếp nối kết cục màn trước (hậu quả, lời hứa, vật đã bị bắt gặp) ở cả lời dẫn lẫn tin nhắn của người liên quan.
10. Khi truyện nhảy thời gian, người thân và nhóm chat chính phải có tin mới. Việc còn dang dở (đơn đang giao, sổ tiết kiệm đến hạn, lời hẹn, khoản nợ) phải được cập nhật.

**Số dư ngân hàng**: số dư màn này = số dư màn trước + các giao dịch mới.
