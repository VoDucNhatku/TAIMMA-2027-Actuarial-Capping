# Khi cắt trần tổng tổn thất theo hợp đồng gặp bài toán chọn mô hình định giá bảo hiểm: Ảnh hưởng đuôi bất đối xứng, suy sụp hiệu chuẩn và kiểm định ngoài tập — Bản dịch (vi)

> id: taimma2027 · nguồn: paper/main.tex · worker: vi-translate · ngôn ngữ đích: vi · ngày: 2026-12-06
> Bản dịch trung thành, đầy đủ. Thuật ngữ kỹ thuật giữ kèm nguyên gốc; xem phần Thuật ngữ (Glossary).

**Đơn vị:** FPT University, Ho Chi Minh Campus, Viet Nam  
**Tác giả:** Tran Loi Kieu Nhi, Vo Duc Nhat  
**Email:** nhiklt2006@gmail.com, voducnhat242006@gmail.com

---

## Tóm tắt (Abstract)

Các đội ngũ định giá bảo hiểm phi nhân thọ (actuarial pricing) thường xuyên áp dụng cắt trần các khoản bồi thường lớn (loss capping) trong quá trình khớp mô hình để những tổn thất cực đoan đơn lẻ không làm mất ổn định các ước lượng hồi quy. Tuy nhiên, việc cắt trần làm biến đổi kỳ vọng có điều kiện (conditional expectation) một cách không đồng đều giữa các kiến trúc mô hình và có thể che giấu tình trạng thiếu hụt quỹ của danh mục trừ khi bước thẩm định và hiệu chuẩn bám sát đúng tổn thất gốc chưa cắt trần. Chúng tôi khảo sát hiện tượng này trên sáu bộ ước lượng kết hợp giữa mô hình tuyến tính tổng quát (generalized linear models) và tăng cường gradient dựa trên biểu đồ tần suất (histogram gradient boosting) với ba cấu trúc: hồi quy tách tần suất Poisson và mức độ Gamma (separated Poisson frequency and Gamma severity regression), hồi quy Tweedie $p = 1.5$ và hồi quy Tweedie $p = 1.9$, qua bốn ngưỡng cắt trần khi huấn luyện (không cắt trần, $200{,}000$, $100{,}000$ và $50{,}000$) cùng ba chế độ hiệu chuẩn (calibration modes) trên $20$ phân đoạn kiểm định chéo xoay vòng (rotating cross-validation folds) với $668{,}897$ hợp đồng bảo hiểm xe cơ giới. Dưới cơ chế cân bằng vô hướng trên tập thẩm định (validation scalar balance), mô hình tăng cường tách tần suất và mức độ giữ hạng nhất ở mọi ngưỡng cắt trần, cải thiện chỉ số Gini Lorenz ngoài tập (out-of-fold Lorenz Gini) từ $0.4494$ khi không cắt trần lên $0.4512$ ở ngưỡng $50{,}000$ với mức tổn thương cực đại tối thiểu (minimax vulnerability) là $0.0720$. Ngược lại, tăng cường Tweedie một giai đoạn chịu méo mó độ lợi chia nhánh (split-gain distortion) trên các tỷ số chưa cắt trần và cải thiện nhất quán ở ngưỡng $50{,}000$ trên cả bốn lượt lặp lại. Mô hình tăng cường Tweedie $1.5$ tăng $+0.0097$ Gini ngoài tập và $+0.0090$ qua $20$ phân đoạn (Wilcoxon $p_{\text{W}} = 7.08 \times 10^{-4}$, kiểm định Nadeau và Bengio hiệu chỉnh chồng chéo $p_{\text{NB}} = 0.1455$ trên toàn bộ phân đoạn và $p_{\text{NB}} = 0.0204$ trên độ lệch Poisson sau khi loại bỏ bồi thường lớn nhất), giảm $21.2\%$ rủi ro lựa chọn bất lợi (minimax exposure), và vượt xuống dưới ngưỡng $p_{\text{NB}} = 0.05$ khi đối chiếu với mô hình tuyến tính tần suất và mức độ ($p_{\text{NB}} = 0.0292$, mức ý nghĩa họ $p_{\text{Holm}} \ge 0.1505$). Các lần đảo thứ hạng Gini thứ cấp giữa các mô hình tuyến tính tách rời khỏi thứ hạng độ lệch và không đạt ý nghĩa thống kê. Các mô hình có cắt trần nhưng không hiệu chuẩn định giá thấp tổng tổn thất danh mục trung bình $24.8\%$ qua các họ mô hình (lên tới mức thiếu hụt $34.1\%$ ở tăng cường Tweedie $1.9$), trong khi hiệu chuẩn đẳng điệu PAVA không ràng buộc (unrestricted isotonic PAVA calibration) trên các phân đoạn thẩm định $20\%$ chứa dày đặc giá trị không đẩy độ lệch Tweedie $1.5$ từ mức $77.29$ đến $80.12$ dưới cân bằng vô hướng lên $91.41$ đến $299.75$ do gộp cụm phần đuôi dưới tại sàn mức phí. Mọi phát hiện đều phản ánh các thực nghiệm CPU đã chạy trên một danh mục công khai và được giới hạn phạm vi tương ứng.

**Từ khóa:** Định giá bảo hiểm xe cơ giới · Cắt trần tổn thất · Tăng cường gradient Tweedie · Mô hình tần suất và mức độ · Tự hiệu chuẩn · Thẩm định mô hình

---

## 1. Mở đầu

Chuyên gia định phí bảo hiểm (actuary) khi xây dựng biểu phí thuần (pure-premium tariff) trên dữ liệu trách nhiệm dân sự xe cơ giới thường đối mặt với một phân phối lệch phải rất gắt, trong đó hầu như toàn bộ hợp đồng không phát sinh chi phí còn một số ít hợp đồng tiêu tốn hàng triệu đơn vị tiền tệ. Trong bộ dữ liệu bảo hiểm xe cơ giới Pháp do Su và Bai công bố [14] ($668{,}897$ hợp đồng, $24{,}944$ hợp đồng có bồi thường dương), chỉ riêng một hợp đồng đã chiếm $6.80\%$ trong tổng số $59.91$ triệu tổn thất ghi nhận. Việc cắt trần tổng chi trả theo hợp đồng ở ngưỡng $200{,}000$ chỉ chạm tới $20$ hợp đồng ($0.003\%$) nhưng loại bỏ $12.92\%$ tổng số tiền bồi thường, trong khi ngưỡng cắt trần $50{,}000$ cắt qua $88$ hợp đồng và $22.67\%$ tổng chi phí của danh mục. Nhằm ngăn các kết cục cực đoan này làm lệch các đường hồi quy, những tài liệu hướng dẫn định giá phổ biến như ví dụ bảo hiểm chính thức của `scikit-learn` [12, 10] thực hiện cắt ngưỡng (`clip`) số tiền bồi thường ở mức $200{,}000$ trên toàn cục trước khi tách tập dữ liệu.

> **Hình 1 (Quy trình kiểm toán):** Tách biệt luồng thực thi biểu phí tương lai (`Đặc trưng X_i, E_i -> Mã hóa chỉ trên Train -> Ma trận 2x3 FS/TW -> Hiệu chuẩn raw/corr/auto -> Biểu phí r_hat = mu_hat`) khỏi các can thiệp huấn luyện và thẩm định (`Cắt min(A_i, c) -> Chọn Dev S_cap vs S_unc -> Test gốc Gini, D_p, Bias -> 4-Rep OOF Minimax G`). Chỉ các đặc trưng khai thác đầu kỳ (pre-period underwriting features) $X_i$ và mức độ phơi nhiễm rủi ro (exposure) $E_i$ đi vào bộ mã hóa; nhãn huấn luyện qua bước cắt trần tổng tổn thất theo hợp đồng $\min(A_i, c)$, dữ liệu phát triển quyết định lựa chọn điều chuẩn ($S_{\text{cap}}$ so với $S_{\text{unc}}$) và hiệu chuẩn ($\kappa_c$ hoặc đẳng điệu $\hat{g}$), và mọi biểu phí đều được chấm điểm trên tổn thất gốc chưa cắt trần qua $20$ phân đoạn xoay vòng và $4$ danh mục ngoài tập (out-of-fold portfolios).

Thao tác cắt ngưỡng thường được áp dụng đồng loạt cho mọi mô hình ứng viên như một bộ ổn định trung tính, nhưng tính đối xứng đó thất bại ở hai khía cạnh. Thứ nhất, cắt trần làm thay đổi đại lượng cần ước lượng (regression estimand) từ kỳ vọng chưa cắt trần có điều kiện $\mathbb{E}[Y \mid X, E]$ sang tỷ suất tổng tổn thất đã cắt trần $\mathbb{E}[\min(A, c)/E \mid X, E]$ [7], kéo giá trị mục tiêu có điều kiện đi xuống và tạo ra hiện tượng định giá thiếu hụt tổng thể (aggregate underpricing) bất cứ khi nào một mô hình chưa hiệu chuẩn khớp trên mục tiêu cắt trần bị đánh giá bằng tổn thất gốc của danh mục. Thứ hai, ngay cả sau khi khôi phục cân bằng danh mục (portfolio balance) trên dữ liệu thẩm định [15, 2], các bộ học tần suất–mức độ (frequency–severity) hai giai đoạn và bộ học Tweedie một giai đoạn truyền dẫn những tổn thất đuôi cực đoan qua các phương trình điểm số (score equations), ma trận Hessian thực nghiệm (observed Hessians) và tiêu chuẩn chia nhánh cây (tree split criteria) khác biệt về mặt cấu trúc. Điều giúp ổn định một cây phí thuần một giai đoạn có thể hầu như không chạm tới, hoặc chỉ làm biến động nhẹ, một mô hình tách riêng số đếm Poisson và mức độ Gamma.

Bài báo này xem xét ba câu hỏi thực tiễn gắn kết với nhau mà không mặc định cắt trần tác động giống nhau lên mọi kiến trúc. Thứ nhất, khi giữ cố định các biến dự báo đầu kỳ và tổn thất kiểm tra chưa cắt trần, liệu việc cắt trần tổng tổn thất theo hợp đồng lúc huấn luyện có ảnh hưởng bất bình đẳng lên mô hình tần suất–mức độ hai giai đoạn và Tweedie một giai đoạn hay làm đảo thứ hạng cạnh tranh? Thứ hai, cơ chế nào bên trong cây tăng cường gradient khiến hồi quy phí thuần trực tiếp nhạy cảm với phần đuôi chưa cắt trần hơn hẳn tăng cường tách hai giai đoạn? Thứ ba, liệu cân chỉnh tỷ lệ danh mục toàn cục (global validation balance scaling) hay tái hiệu chuẩn đẳng điệu cục bộ (local isotonic recalibration) có triệt tiêu được sai lệch mục tiêu, phương sai chia tách hữu hạn mẫu và độ tổn thương lựa chọn bất lợi (adverse-selection vulnerability) dưới so sánh Lorenz có sắp xếp [3, 4] hay không?

Để cô lập các cơ chế này mà không để rò rỉ thông tin bồi thường tương lai, chúng tôi vận hành quy trình ở Hình 1 qua bốn lượt lặp lại kiểm định chéo năm phân đoạn xoay vòng (tổng cộng $20$ phân đoạn) trên $668{,}897$ hợp đồng. Hai giai đoạn `FS-HGB` duy trì ổn định qua các ngưỡng cắt trần và dẫn đầu ở mọi chỉ tiêu (Gini ngoài tập $0.4494$ không cắt trần và $0.4512$ ở mức $50{,}000$, cùng mức tổn thương minimax $0.0720$). Trong khi đó, tăng cường Tweedie một giai đoạn cải thiện dưới $c=50{,}000$ ở cả bốn lượt lặp lại, ngoại trừ một nhịp giảm nhẹ $0.0020$ từ $200\text{k}$ xuống $100\text{k}$ ở Lượt 3. Tính chung, `TW15-HGB` tăng $+0.0097$ Gini ngoài tập và $+0.0090$ qua $20$ phân đoạn ($p_{\text{W}}=7.08\times 10^{-4}$ so với $p_{\text{NB}}=0.1455$), rút gọn $10.14$ điểm độ lệch Poisson $D_{\text{P10}}$ ($p_{\text{W}}=1.34\times 10^{-4}$, $p_{\text{NB}}=0.1177$), và hạ độ tổn thương minimax từ $0.1776$ xuống $0.1399$. Việc cắt trần cũng đưa `TW15-HGB` ($p_{\text{NB}}=0.0292$) và `TW19-HGB` ($p_{\text{NB}}=0.0323$) xuống dưới ngưỡng $0.05$ so với `FS-GLM` tại $50\text{k}$ trước hiệu chỉnh đa kiểm định ($p_{\text{Holm}} \ge 0.1505$; kiểm định tương tác $p_{\text{NB}}=0.236$–$0.303$, $p_{\text{W}}=0.002$–$0.012$). Trong nhóm mô hình tuyến tính, `TW15-GLM` vượt qua `FS-GLM` về Gini ngoài tập ($0.4243$ so với $0.4221$, $p_{\text{NB}}=0.9265$) dù độ lệch Poisson xấu đi ($1633.60$ thành $1641.19$, $p_{\text{NB}}=0.7619$). Cuối cùng, chúng tôi chứng minh hiện tượng suy sụp bước Newton (Newton-step collapse) trong `PP-HGB` không điều chuẩn, giải thích tại sao cân chỉnh vô hướng giữ nguyên thứ tự xếp hạng trong khi tránh được gai độ lệch biên của PAVA không ràng buộc [16], và chỉ ra cách tổng hợp ngoài tập xoay vòng triệt tiêu biến thiên sai lệch do chia phân đoạn (từ $0.263$ xuống còn $\le 0.0024$).

Chúng tôi giữ rõ các giới hạn phạm vi nghiên cứu. Toàn bộ thực nghiệm khảo sát một danh mục công khai đã qua xử lý của doanh nghiệp bảo hiểm, trong đó tổng tiền bồi thường theo hợp đồng được tái dựng từ số lần bồi thường và mức độ trung bình; dữ liệu công khai không cung cấp hạn mức bồi thường theo từng vụ trong hợp đồng, dấu thời gian theo lịch và trượt giá theo thời gian. Do đó, các kết quả phản ánh tính nhạy của bộ ước lượng định phí và phương pháp thẩm định trên danh mục đuôi nặng này, thay vì các khẳng định phổ quát cho những nghiệp vụ bảo hiểm khác.

---

## 2. Nghiên cứu liên quan

Định giá bảo hiểm phi nhân thọ kinh điển phân tách phí thuần thành tần suất bồi thường (claim frequency) và mức độ bình quân có điều kiện (conditional average severity) [9], thường ghép mô hình GLM Poisson cho số đếm với GLM Gamma cho mức độ dưới hàm liên kết log, hoặc mở rộng sang cấu trúc phụ thuộc giữa số đếm và mức độ [6]. Su và Bai [14] đã so sánh GLM độc lập và phụ thuộc số đếm, mô hình cộng tính tổng quát và tăng cường gradient ngẫu nhiên (stochastic gradient boosting) [5] trên bảng dữ liệu xe cơ giới Pháp $668{,}897$ hợp đồng trích xuất từ `freMTPL2`, kết luận rằng tăng cường tần suất–mức độ có phụ thuộc cải thiện tổn thất ngoài mẫu và Gini minimax [4]. Tuy nhiên, cần lưu ý rằng khi dự báo biểu phí tương lai không thể điều kiện hóa trên số lần bồi thường chưa quan sát ở tập kiểm tra, và Su cùng Bai chỉ đánh giá trên một phép chia duy nhất tỷ lệ $2/3$–$1/3$ mà chưa nghiên cứu độ nhạy cắt trần tổn thất. Hồi quy phức hợp Poisson–Gamma Tweedie trực tiếp [13] và phiên bản cây tăng cường `TDboost` [17] cung cấp hướng tiếp cận một giai đoạn mô hình hóa đồng thời tổn thất liên tục chứa nhiều số không; thiết kế đối xứng $2 \times 3$ của chúng tôi đặt phiên bản tuyến tính và cây tăng cường của cả hai trường phái trên cùng bộ biến dự báo tương lai và ngân sách điều chuẩn giống hệt nhau.

Xử lý tổn thất cực đoan trải rộng từ các mô hình hợp lý kiểm duyệt (censored-likelihood) trong giáo trình cho hạn mức hợp đồng [7], khớp mức độ toàn cục ghép mảnh Erlang–Pareto (spliced Erlang–Pareto fits) [11], tới cắt ngưỡng thực dụng (pragmatic winsorization) trong các quy trình dự báo như tài liệu bảo hiểm của `scikit-learn` [12, 10], vốn gọi thẳng `ClaimAmount.clip(upper=200000)`, cắt ngưỡng số lần bồi thường và exposure trên toàn cục tập `freMTPL2` trước khi chia tập huấn luyện và kiểm tra. Trong khi các nghiên cứu ghép mảnh trước đây tập trung vào ước lượng tham số phần đuôi cho từng vụ bồi thường đơn lẻ, các bộ chuẩn đối sánh dự báo hiện có chưa tách bạch một cách hệ thống việc cắt trần tổn thất khi huấn luyện khỏi việc cắt ngưỡng exposure, cũng như chưa kiểm định xem huấn luyện có cắt trần có làm đảo thứ hạng giữa các kiến trúc khi chấm trên tổng tổn thất gốc của danh mục hay không. Điểm khác biệt của kiểm toán này là một thí nghiệm đối chứng qua bốn mức cắt trần mà vẫn giữ nguyên biến dự báo, phép chia tập và mục tiêu đánh giá chưa cắt trần, qua đó kiểm định đảo hạng giữa các kiến trúc và độ nhạy khi bỏ các vụ bồi thường lớn nhất.

Ngay cả khi không cắt trần tổn thất, các hàm liên kết phi chính tắc (non-canonical links) và mô hình cây dừng sớm (early-stopped trees) hoặc mạng nơ-ron đều đánh mất tính chất cân bằng danh mục vốn được đảm bảo ở GLM chính tắc [15]. Denuit, Charpentier và Trufin [2] đã hình thức hóa tính trội Bregman–Tweedie và đưa ra khái niệm tự hiệu chuẩn cục bộ (local autocalibration), $\pi(X) = \mathbb{E}[Y \mid \pi(X)]$, khôi phục cân bằng cục bộ qua hồi quy GLM mượt hóa cục bộ trên dự báo ban đầu (đồng thời minh họa trực quan tác động của việc chỉ giữ các bồi thường dưới $10{,}000$ khi huấn luyện). Ở một hướng riêng biệt, Wüthrich và Ziegel [16] hình thức hóa tái hiệu chuẩn đẳng điệu bằng thuật toán bể giá trị lân cận vi phạm (pool-adjacent-violators, PAVA) phi tham số, cảnh báo rõ tại Mục 3.2 về hiện tượng quá khớp khối biên (boundary block overfitting) trên mẫu thẩm định hữu hạn, và minh họa PAVA trong mẫu trên dữ liệu mức độ Gamma dương nghiêm ngặt ($Y_i > 0$). Việc kiểm định thuật toán PAVA của `scikit-learn` không ràng buộc (vốn nội suy tuyến tính từng đoạn giữa các đầu mút khối) ở ngoài mẫu trên phân đoạn thẩm định thưa $20\%$ của phí thuần chứa dày đặc giá trị không ($96.27\%$ bằng không) giúp lượng hóa chế độ hỏng ở biên: các nhóm rủi ro thấp không có bồi thường bị gộp về sàn mức phí dương, gây gai đột biến độ lệch Tweedie-$1.5$ qua cực $4 y \mu^{-0.5}$ mỗi khi xuất hiện bồi thường ở tập kiểm tra tại đó, trong khi cân chỉnh vô hướng trên tập phát triển bảo toàn nguyên vẹn thứ tự Lorenz mà không bị quá khớp ở biên.

---

## 3. Cơ sở lý thuyết và các đại lượng đánh giá

Xét một danh mục gồm $n$ hợp đồng bảo hiểm xe cơ giới đánh chỉ số $i \in \{1,\dots,n\}$. Mỗi bản ghi cung cấp các hiệp biến khai thác đầu kỳ (pre-period underwriting covariates) $X_i \in \mathcal{X}$, mức phơi nhiễm rủi ro của hợp đồng (policy exposure) $E_i \in (0, 2.01]$ tính theo năm-hợp đồng, số lần bồi thường thực tế $N_i \in \mathbb{Z}_{\ge 0}$, và mức độ bồi thường bình quân thực tế $S_i > 0$ khi $N_i > 0$ (không xác định về mặt cấu trúc khi $N_i = 0$). Tái dựng tổng tổn thất ghi nhận theo hợp đồng cho ra $A_i = N_i S_i$ với $N_i > 0$ và $A_i = 0$ trong trường hợp còn lại, cùng tỷ suất phí thuần thực nghiệm $Y_i = A_i / E_i$.

Dưới ngưỡng cắt trần tổng tổn thất theo hợp đồng khi huấn luyện $c \in \{\infty, 200{,}000, 100{,}000, 50{,}000\}$, tổn thất chưa cắt trần thỏa mãn phép phân tách đại số chính xác [7]:

$$A_i = A_i^{(c)} + (A_i - c)_+, \qquad A_i^{(c)} = \min(A_i, c)$$

*(Phương trình 1)*

trong đó $(u)_+ = \max(u, 0)$. Đối với mô hình hai giai đoạn đánh trọng số bởi $E_i$ và $N_i$, Giai đoạn 1 ước lượng tỷ suất tần suất có điều kiện đánh trọng số exposure $\lambda(X_i) = \mathbb{E}[N_i \mid X_i, E_i]/E_i$ trên $(N_i/E_i, E_i)$ độc lập với $c$, còn Giai đoạn 2 khớp mức độ có điều kiện đánh trọng số số đếm $\nu_c(X_i) = \mathbb{E}[A_i^{(c)} \mid X_i, N_i > 0] / \mathbb{E}[N_i \mid X_i, N_i > 0]$ trên $(A_i^{(c)} / N_i, N_i)$. Đối với bộ ước lượng một giai đoạn đánh trọng số $E_i$, tỷ số mục tiêu là $\mu_c(X_i) = \mathbb{E}[A_i^{(c)} \mid X_i, E_i] / E_i$ trên $(Y_i^{(c)}, E_i)$ với $Y_i^{(c)} = A_i^{(c)} / E_i$. Trong suốt toàn bộ nghiên cứu, $N_i$ và $S_i$ bị loại bỏ nghiêm ngặt khỏi tập đặc trưng $X_i$.

Để đánh giá dự báo $\hat{r}_i$ (tỷ suất phí thuần trên mỗi đơn vị exposure) trên mục tiêu gốc chưa cắt trần cố định $Y_i = A_i / E_i$ mà không bị biến dạng thang đo khi thay đổi $c$, chúng tôi theo dõi bốn tiêu chí bổ trợ lẫn nhau [2, 3, 4]:

1. **Độ chệch danh mục tổng hợp (Aggregate Portfolio Bias):** $B(\hat{r}) = \left(\sum_{i=1}^n E_i \hat{r}_i\right) / \left(\sum_{i=1}^n A_i\right)$, đo lường mức độ đủ phí toàn cục ($B=1.0$ biểu thị cân bằng tuyệt đối).
2. **Các độ lệch Bregman Tweedie-$p$ chuẩn tắc (Proper Tweedie-$p$ Bregman Deviances, $p \in \{1.0, 1.5, 1.9\}$):** Với trọng số đơn vị $E_i$ và tỷ suất dự báo $\hat{r}_i > 0$,

$$D_p(Y, \hat{r}) = \frac{1}{\sum_{i=1}^n E_i} \sum_{i=1}^n E_i \, d_p(Y_i, \hat{r}_i)$$

*(Phương trình 2)*

trong đó $d_1(y, \mu) = 2\bigl[y \log(y/\mu) - (y - \mu)\bigr]$ (độ lệch Poisson, $D_{\text{P10}}$) và với $p \in (1, 2)$,

$$d_p(y, \mu) = 2\left(\frac{y^{2-p}}{(1-p)(2-p)} - \frac{y\,\mu^{1-p}}{1-p} + \frac{\mu^{2-p}}{2-p}\right)$$

*(Phương trình 3)*

([13, 2]). Lưu ý rằng $D_{\text{P10}}$ và $D_{1.5}$ vẫn là quy tắc chấm điểm chuẩn tắc nghiêm ngặt (strictly proper scoring rules) cho $\mathbb{E}[Y \mid X]$ dưới tổn thất gốc chưa cắt trần ngay cả khi $Y$ chứa các giá trị bằng không chính xác và một phần đuôi dương liên tục.

3. **Chỉ số Gini Lorenz có sắp xếp theo trọng số exposure (gộp đồng hạng / Tie-Grouped):** Chia các hợp đồng thành $K$ bậc tỷ suất phí thuần phân biệt đã sắp xếp $r_{(1)} < \dots < r_{(K)}$ (cộng dồn $E_i$ và $A_i$ trong từng bậc đồng hạng $k$: $E_{(k)} = \sum_{i: \hat{r}_i = r_{(k)}} E_i$, $A_{(k)} = \sum_{i: \hat{r}_i = r_{(k)}} A_i$) và đặt tỷ phần tích lũy $F_E(m) = \sum_{k=1}^m E_{(k)} / \sum_{i=1}^n E_i$ và $F_L(m) = \sum_{k=1}^m A_{(k)} / \sum_{i=1}^n A_i$ cho ra $\text{Gini}(\hat{r}) = 1 - 2\int_0^1 F_L(F_E^{-1}(u))\,du$ [3, 12]. Việc gộp nhóm các giá trị bằng nhau ngăn sự phụ thuộc tùy tiện vào thứ tự dòng đối với các biểu phí tái hiệu chuẩn hằng số từng đoạn, và việc sắp xếp theo *tỷ suất* $\hat{r}_i$ thay vì tổng phí hợp đồng $E_i \hat{r}_i$ là thiết yếu: sắp xếp một mô hình nền hằng số theo $E_i r_0$ thực chất là xếp theo thời hạn hợp đồng thay vì cường độ rủi ro, sinh ra Gini khác không giả tạo. Sắp xếp theo tỷ suất kèm gộp đồng hạng đảm bảo $\text{Gini}(r_0) = 0$ và tính bất biến tỷ lệ $\text{Gini}(\kappa \hat{r}) = \text{Gini}(\hat{r})$ với mọi $\kappa > 0$.
4. **Gini hai chiều Frees–Meyers–Cummings và độ tổn thương Minimax (Two-Way Gini and Minimax Vulnerability):** Cho trước một biểu phí nền $B(X_i)$ và một biểu phí thay thế $T(X_i)$, các hợp đồng được sắp xếp theo tỷ lệ tương đối (relativity) $R_i = T(X_i)/B(X_i)$, tích lũy phí nền $E_i B(X_i)$ theo trục ngang và tổn thất thực tế $A_i$ theo trục dọc để thu được $G(B, T)$ [4, 14]. Giá trị $G(B, T)$ càng cao nghĩa là đối thủ $T$ càng dễ hớt váng các rủi ro sinh lời từ nhà bảo hiểm hiện hữu $B$; do đó một nhà bảo hiểm lựa chọn biểu phí minimax tối thiểu hóa $\max_{T \neq B} G(B, T)$.

---

## 4. Cơ chế ảnh hưởng đuôi và quy trình kiểm toán

Tại sao cắt trần tổng tổn thất theo hợp đồng lại tác động lên tăng cường gradient Tweedie một giai đoạn khác với tăng cường tần suất–mức độ hai giai đoạn? Kiểm tra gradient bậc nhất và đạo hàm bậc hai thực nghiệm chính xác (observed Hessian) được cài đặt trong bộ tăng cường biểu đồ tần suất của `scikit-learn` [10] giải thích trực tiếp sự bất đối xứng này.

Dưới hàm liên kết log $\mu_i = \exp(\eta_i)$, lấy đạo hàm hai lần hàm *nửa độ lệch (half-deviance)* đánh trọng số exposure $\frac{1}{2} E_i d_p(Y_i, \mu_i)$ (cài đặt trong `scikit-learn` là `HalfPoissonLoss` và `HalfTweedieLoss`) theo biên thô $\eta_i$ cho gradient và Hessian thực nghiệm của từng hợp đồng với $p \in [1, 2)$:

$$g_i = \mu_i^{1-p}\bigl(E_i \mu_i - A_i\bigr), \qquad h_i^{\text{obs}} = (2 - p)E_i \mu_i^{2-p} + (p - 1)\mu_i^{1-p} A_i$$

*(Phương trình 4)*

(suy ra từ $\frac{1}{2}E_i$ (3) với $Y_i = A_i/E_i$; đã kiểm tra khớp số với `HalfPoissonLoss` và `HalfTweedieLoss` tại $A_i = 1{,}000, E_i = 0.5, \mu_i = 100$, cho giá trị $(-950.0, 50.0)$ ở $p=1$ và $(-95.0, 52.5)$ ở $p=1.5$). Trong tăng cường gradient biểu đồ tần suất [5, 10], bước Newton tối ưu tại lá $\gamma_m$ (optimal Newton leaf step) trên tập mẫu của lá $\mathcal{I}_m$ với tham số điều chuẩn $L_2$ $\lambda_2 \ge 0$ là

$$\gamma_m = -\frac{\sum_{i \in \mathcal{I}_m} g_i}{\sum_{i \in \mathcal{I}_m} h_i^{\text{obs}} + \lambda_2} = \frac{\sum_{i \in \mathcal{I}_m} \mu_i^{1-p} (A_i - E_i \mu_i)}{\sum_{i \in \mathcal{I}_m} \bigl[(2-p)E_i \mu_i^{2-p} + (p-1)\mu_i^{1-p}A_i\bigr] + \lambda_2}$$

*(Phương trình 5)*

Phương trình (5) lý giải hai hành vi đối lập nhau. Tại $p=1$ (hàm mất mát phí thuần Poisson, `PP-HGB`), số hạng giảm chấn phần đuôi $(p-1)\mu_i^{1-p}A_i$ triệt tiêu hoàn toàn, chỉ còn lại $h_i^{\text{obs}} = E_i\mu_i$. Đưa một bồi thường đơn lẻ $4.08\text{M}$ vào một lá có nền dự báo $\mu_i \approx 100$ sẽ ép ra bước nhảy $\gamma_m$ lớn hơn thang đơn vị nhiều bậc độ lớn, làm hàm mũ liên kết $\exp(\text{lr}\cdot\gamma_m)$ mất ổn định trừ phi giảm tốc độ học hoặc cắt trần $A_i$. Với Tweedie $p \in (1,2)$, thành phần $(p-1)\mu_i^{1-p}A_i$ xuất hiện ở mẫu số khiến một bồi thường lớn đơn lẻ thỏa mãn cận trên $\gamma_m \le 1/(p-1)$ (tránh nổ số học theo chiều dương), nhưng vẫn còn hai biến dạng tinh vi hơn: (i) trên $96.27\%$ hợp đồng không có bồi thường ($A_i = 0$), độ cong thực nghiệm co lại thành $(2-p)\mu_i^{1-p} E_i\mu_i$ (giảm tổng cộng $631\times$ ở $p=1.9, \mu_i=100, E_i=0.5$, từ $50.0$ tại $p=1$ xuống $0.0792$, điều này cũng khuếch đại mức độ kìm hãm hiệu dụng trên cùng lưới $\lambda_2$ chưa co giãn), và (ii) bài toán cực đại hóa độ lợi chia nhánh cây $\bigl(\sum g_i\bigr)^2 / \bigl(\sum h_i^{\text{obs}} + \lambda_2\bigr)$ tiếp tục bị chi phối bất cân xứng bởi bình phương các cú sốc tử số chưa cắt trần $\bigl(\mu_i^{1-p}A_i\bigr)^2$ đi kèm các mức exposure phân số nhỏ $E_i < 1$ vốn làm co phần bù kỳ vọng $E_i\mu_i$ và độ cong không bồi thường so với các bồi thường $A_i$ chưa suy giảm.

Ngược lại, `FS-HGB` hai giai đoạn tách biệt rủi ro số lượng khỏi độ lớn tiền bồi thường. Giai đoạn 1 tối ưu hóa nửa độ lệch Poisson trên số đếm nguyên bị chặn $N_i \in \{0,\dots,16\}$, nơi $g_i^{(1)} = E_i \lambda_i - N_i$ hoàn toàn không nhạy với giá trị tiền bồi thường và bất biến qua mọi ngưỡng cắt trần $c$. Giai đoạn 2 khớp nửa độ lệch Gamma ($p=2$, `HalfGammaLoss`) chỉ trên $24{,}944$ hợp đồng có bồi thường dương được đánh trọng số bởi số đếm nguyên $N_i$, cho gradient và Hessian thực nghiệm

$$g_i^{(2)} = N_i\left(1 - \frac{S_i}{\nu_i}\right), \qquad h_i^{(2,\text{obs})} = N_i \frac{S_i}{\nu_i} = \frac{A_i}{\nu_i}$$

*(Phương trình 6)*

(thu được bằng cách thay $p=2$, trọng số $N_i$ và $S_i = A_i/N_i$ vào (4); đã kiểm chứng số học với `HalfGammaLoss` tại $N_i=1, A_i = 1{,}000, \nu_i = 100$: $(g_i^{(2)}, h_i^{(2,\text{obs})}) = (-9.0, 10.0)$). Lưu ý rằng Giai đoạn 2 hoạt động hoàn toàn bên trong tiểu quần thể $3.73\%$ hợp đồng có bồi thường mà không bị co độ cong từ $96.27\%$ hợp đồng bằng không, đánh trọng số các vụ bồi thường dương bằng số đếm nguyên $N_i \ge 1$ thay vì exposure phân số pha loãng $E_i < 1$, và áp đặt một cận trên *một phía* cho bước nhảy lá $\gamma_m = 1 - (\sum_{i\in\mathcal{I}_m} N_i)/(\sum_{i\in\mathcal{I}_m} A_i/\nu_i) \le 1$ khi $\lambda_2=0$ (rút gọn thành $\gamma_m = 1 - N_i\nu_i/A_i \le 1$ cho lá đồng nhất hoặc lá đơn điểm, ngăn nổ hàm mũ liên kết theo chiều đi lên từ các bồi thường cực lớn $A_i \gg N_i\nu_i$, dù những bồi thường dương nhỏ vẫn có thể tạo bước âm lớn chẳng hạn $\gamma_m = -99$ tại $N_i=1, S_i=1, \nu_i=100$), trong khi cắt trần $A_i$ ở mức $c$ chỉ tỉa nhẹ mức độ bình quân đa bồi thường $A_i^{(c)}/N_i$ mà không làm thay đổi cấu trúc chia nhánh của Giai đoạn 1. Ngược lại, cắt trần $A_i$ trong tăng cường Tweedie một giai đoạn loại bỏ những đỉnh tử số cực đoan trong (5) vốn chi phối việc chọn nhánh biểu đồ trên toàn bộ $668{,}897$ hợp đồng.

### Thuật toán 1: Kiểm toán $4 \times 5$ xoay vòng chống rò rỉ dữ liệu cho cắt trần, hiệu chuẩn và OOF

- **Đầu vào:** Bảng kiểm toán $\mathcal{D} = \{(X_i, E_i, N_i, A_i)\}_{i=1}^{668{,}897}$; các ngưỡng $\mathcal{C} = \{\infty, 200\text{k}, 100\text{k}, 50\text{k}\}$; hạt giống $\{101, 202, 303, 404\}$.
- **Đầu ra:** Chỉ số kiểm tra $20$ phân đoạn, $4$ mảng dự báo OOF đầy đủ, kiểm định Nadeau–Bengio, Gini minimax $G(B, T)$.
1. Với mỗi lượt lặp $r \in \{0,1,2,3\}$ và mỗi phân đoạn $k \in \{0,1,2,3,4\}$:
   - Chia $\mathcal{D}$ thành $\mathcal{T}_{\text{te}} = F_k$ ($20\%$), $\mathcal{T}_{\text{dv}} = F_{(k+1)\bmod 5}$ ($20\%$), $\mathcal{T}_{\text{tr}} = \mathcal{D}\setminus(\mathcal{T}_{\text{te}}\cup\mathcal{T}_{\text{dv}})$ ($60\%$) *(các tập rời nhau)*.
   - Khớp bộ tiền xử lý one-hot/chuẩn hóa cho GLM và thứ tự cho HGB chỉ trên $\mathcal{T}_{\text{tr}}[X]$ *(không rò rỉ $N_i, S_i$)*.
   - Khớp mô hình tần suất một lần mỗi phân đoạn trên $(N_i/E_i, E_i)$; chọn $\alpha_{\text{freq}}^\star$ (GLM) hoặc $\lambda_2^\star$ (HGB) bằng độ lệch Poisson trên $\mathcal{T}_{\text{dv}}$.
   - Với mỗi ngưỡng cắt huấn luyện $c \in \mathcal{C}$ và mỗi họ mô hình $m \in \{1,\dots,6\}$:
     - Khớp lưới điều chuẩn trên nhãn huấn luyện $\mathcal{T}_{\text{tr}}$ đã cắt trần $A_i^{(c)} = \min(A_i, c)$ *(HGB dùng $10\%$ $\mathcal{T}_{\text{tr}}$ để dừng sớm)*.
     - Chọn ứng viên thắng bằng độ lệch Tweedie-$1.5$ trên $\mathcal{T}_{\text{dv}}$ dưới $S_{\text{unc}}$ (sau $\kappa$) và $S_{\text{cap}}$ (nhãn cắt trần).
     - Tính `raw` ($1.0$), `corr` ($\kappa = \sum_{\text{dv}} A_i / \sum_{\text{dv}} E_i r_i$), và `auto` (đẳng điệu trên dev + $\kappa_{\text{iso}}$).
     - Đánh giá tập $\mathcal{T}_{\text{te}}$ nguyên vẹn dưới $A_i$ đầy đủ, loại top-$1$, loại top-$5$ và nhãn cắt $A_i^{(c)}$.
2. Lắp ghép $4$ danh mục OOF $668{,}897$ hợp đồng; tính ma trận $G(B,T)$ và kiểm định Nadeau–Bengio ($\text{df}=19$).

Thuật toán 1 hiện thực hóa quy trình của chúng tôi: bước chia tách và tiền xử lý giữ bộ mã hóa và mô hình số đếm bất biến qua các ngưỡng cắt; bước huấn luyện khớp lưới $2 \times 3$ trên nhãn huấn luyện đã cắt trần (HGB dùng dừng sớm nội bộ $10\%$); bước lựa chọn đối chiếu bộ chọn $S_{\text{cap}}$ (chấm thô trên tập phát triển cắt trần) với $S_{\text{unc}}$ (chấm sau cân bằng vô hướng $\kappa$ trên độ lệch Tweedie-$1.5$ của tập phát triển chưa cắt trần) song song với `raw`/`corr`/`auto`; và bước cuối ghép thành bốn danh mục OOF đầy đủ cho ma trận Frees–Meyers–Cummings.

---

## 5. Thiết lập thực nghiệm

**Bộ dữ liệu và mức độ tập trung phần đuôi.** Chúng tôi phân tích danh mục bảo hiểm xe cơ giới bổ trợ chính thức từ Su và Bai [14] (`plos-0238000-motor.csv`, mã SHA-256 đã xác minh `1aefa146...b207941`), gồm $668{,}897$ hợp đồng duy nhất và $24{,}944$ ($3.73\%$) hợp đồng có bồi thường dương, hoàn toàn không có giá trị khuyết ngoài sự vắng mặt mang tính cấu trúc của `ClaimSev` trên $643{,}953$ hợp đồng bằng không. Tái dựng $A_i = N_i S_i$ cho tổng tổn thất ghi nhận $59{,}909{,}759.83$ đơn vị. Như Bảng 1 cho thấy, tổn thất của danh mục tập trung cực mạnh ở phần đuôi phải: nhóm $1\%$ hợp đồng có bồi thường lớn nhất ($249$ hợp đồng) chiếm $37.86\%$ toàn bộ tổn thất, một hợp đồng lên tới $4{,}075{,}401$ ($6.80\%$ tổng tổn thất danh mục), và việc cắt trần tại $200{,}000$, $100{,}000$ và $50{,}000$ chỉ chạm vào từ $20$ tới $88$ hợp đồng nhưng loại bỏ $12.92\%$ tới $22.67\%$ chi phí bồi thường ghi nhận. Nhất quán với Bảng 4 của Su và Bai, chúng tôi mã hóa bảy biến phân loại (`Area`, `VehPower`, `VehAge`, `DrivAge`, `VehBrand`, `VehGas`, `Region`) và hai biến liên tục (`BonusMalus`, `LogDensity`); trong quá trình tự kiểm toán sơ bộ, chúng tôi đã sửa một lỗi ở bản nháp đầu tiên từng xử lý biến rời rạc `Area` như biến liên tục và sắp xếp đường Lorenz theo số tiền hợp đồng thay vì tỷ suất phí thuần.

**Bảng 1.** *Mức độ tập trung phần đuôi và tác động của cắt trần tổng tổn thất theo hợp đồng trên danh mục xe cơ giới Pháp $668{,}897$ hợp đồng (tổng tổn thất ghi nhận $59{,}909{,}759.83$; hợp đồng đơn lẻ lớn nhất $= 4{,}075{,}401$, tương đương $6.80\%$ tổng danh mục).*

| Ngưỡng cắt trần $c$ | Hợp đồng $> c$ | Tỷ trọng hợp đồng | Tổn thất bị cắt | Tỷ trọng tổn thất |
|---|---:|---:|---:|---:|
| `200,000` | `20` | `0.0030%` | `7,737,579.42` | `12.92%` |
| `100,000` | `42` | `0.0063%` | `10,652,323.96` | `17.78%` |
| `50,000`  | `88` | `0.0132%` | `13,578,581.66` | `22.67%` |

**Ma trận mô hình, lưới siêu tham số và kiểm định thống kê.** Sử dụng `scikit-learn 1.9.1`, các mô hình GLM dùng mã hóa one-hot, biến số đã chuẩn hóa và bộ giải `newton-cholesky` qua các lưới hai điểm tinh chỉnh trên tập phát triển: `FS-GLM` tinh chỉnh $\alpha_{\text{freq}} \in \{10^{-5}, 10^{-2}\}$ và $\alpha_{\text{sev}} \in \{0.1, 10.0\}$; `TW15/TW19-GLM` tinh chỉnh $\alpha \in \{0.01, 1.0\}$. `HGB` sử dụng biến phân loại có thứ tự, $\text{lr}=0.05$, tối đa $300$ cây có dừng sớm, và $L_2 \in \{0.1, 10.0\}$ cho số đếm Poisson (`max_leaf_nodes=31`, `min_samples_leaf=200`) cùng $\{1.0, 50.0\}$ cho mức độ Gamma (`FS-HGB`, $15$ lá, tối thiểu $100$ mẫu/lá) và `HalfTweedieLoss` ($15$ lá, tối thiểu $200$ mẫu/lá; dùng chung lưới $\lambda_2$ chưa co giãn giữa các giá trị $p$). Sau phép chạy thử $240.4\text{ s}$, toàn bộ $20$ phân đoạn hoàn tất trên CPU $12$ luồng ($6$ luồng song song, $4{,}257.4\text{ s}$ bao gồm lưu trữ mảng OOF đầy đủ; $2{,}880$ dòng kết quả, vượt qua $7/7$ kiểm thử đơn vị và $13/13$ kiểm tra đột biến). Các đối chiếu theo cặp phân đoạn sử dụng hiệu chỉnh chồng chéo Nadeau–Bengio ($\text{df}=19$, hệ số phương sai $1/20 + 0.2/0.6 = 0.3833$) [8] và kiểm định Wilcoxon, đồng thời ghi nhận rằng kiểm định chéo $K$-phân đoạn không có ước lượng phương sai không chệch phổ quát [1] và các phát biểu trên toàn bảng cần kiểm soát lỗi họ Holm. Một chẩn đoán tại Fold-0 kiểm tra riêng `PP-HGB` qua lưới $(\text{lr}, \lambda_2) \in \{(0.10, 0), (0.05, 0), (0.05, 10), (0.05, 100)\}$.

---

## 6. Kết quả và thảo luận

> **Hình 2 (Biểu đồ `paper/figures/fig_capping_crossover.pdf`):** Hiệu năng ngoài tập toàn danh mục ($4$ lượt lặp $\times$ $668{,}897$ hợp đồng, đã khôi phục cân bằng `corr`) trên tổn thất gốc chưa cắt trần qua các ngưỡng cắt. Mô hình hai giai đoạn `FS-HGB` giữ vững vị trí dẫn đầu và gần như đi ngang, trong khi hai mô hình một giai đoạn `TW15-HGB` và `TW19-HGB` cải thiện rõ độ chính xác ròng khi ngưỡng cắt thắt chặt. Trong nhóm GLM, `TW15-GLM` vượt lên trên `FS-GLM` về Gini tại ngưỡng $100\text{k}$–$50\text{k}$ nhưng lại xấu đi về độ lệch Poisson.

Hình 2 và Bảng 2 tóm tắt bức tranh thực nghiệm cốt lõi qua tất cả $20$ phân đoạn và $4$ lượt đánh giá OOF toàn danh mục dưới cơ chế khôi phục cân bằng nhân chỉ trên tập phát triển (`corr`) và chọn siêu tham số bám mục tiêu gốc ($S_{\text{unc}}$).

### 6.1. Độ ổn định thứ hạng đầu bảng cùng tính nhạy đuôi bất đối xứng

Trái với kỳ vọng rằng cắt trần mạnh khi huấn luyện sẽ lật đổ mô hình dẫn đầu, tăng cường tần suất–mức độ hai giai đoạn (`FS-HGB`) nắm giữ vị trí số một ở mọi ngưỡng cắt và mọi thước đo. Trên bốn danh mục OOF đầy đủ (Bảng 2), `FS-HGB` đạt Gini không cắt trần $0.4494$ ($\text{SD } 0.0067$) và độ lệch Poisson $1588.03$, dịch chuyển rất ít lên $0.4512$ và $1587.53$ tại $c=50{,}000$ ($p_{\text{NB}} = 0.7110$ cho Gini qua $20$ phân đoạn, $p_{\text{NB}} = 0.9578$ cho $D_{\text{P10}}$). Mô hình tuyến tính `FS-GLM` duy trì độ ổn định tương tự về khả năng phân biệt rủi ro (Gini OOF $0.4207$ lên $0.4221$, $p_{\text{NB}} = 0.6514$), còn độ lệch Poisson OOF tăng nhẹ từ $1640.00$ lên $1643.83$.

Các bộ ước lượng cây Tweedie một giai đoạn phản ứng mạnh hơn hẳn với ngưỡng cắt trần huấn luyện. Khi khớp trên tổn thất chưa cắt trần, `TW15-HGB` tụt sau `FS-HGB` $0.0145$ Gini OOF ($0.4349$ so với $0.4494$) và $24.43$ điểm độ lệch Poisson ($1612.46$ so với $1588.03$), còn `TW19-HGB` tụt sâu hơn ở $0.4314$ Gini và $1625.44$ độ lệch. Thắt chặt ngưỡng cắt về $50{,}000$ giúp `TW15-HGB` cải thiện qua từng lượt lặp lại ($+0.0130, +0.0089, +0.0069, +0.0101$ Gini OOF, trung bình $+0.0097$ lên $0.4446$) và giảm độ lệch Poisson OOF trên cả bốn lượt ($-13.47, -13.74, -6.02, -7.32$, trung bình $-10.14$ xuống $1602.33$). Trên $20$ phân đoạn xoay vòng, kiểm định Wilcoxon xác nhận mức tăng theo cặp nhất quán tại $50{,}000$ cho cả `TW15-HGB` ($+0.0090$ Gini phân đoạn, $p_{\text{W}}=7.08\times 10^{-4}$; $-10.14$ $D_{\text{P10}}$ phân đoạn, $p_{\text{W}}=1.34\times 10^{-4}$) lẫn `TW19-HGB` ($+0.0118$ Gini phân đoạn, $+0.0147$ Gini OOF lên $0.4461$, $p_{\text{W}}=0.0023$; $-12.82$ $D_{\text{P10}}$ phân đoạn, $p_{\text{W}}=0.0136$). Tuy vậy, các kiểm định Nadeau–Bengio trên toàn bộ phân đoạn vẫn chưa đạt ý nghĩa thống kê do các tổn thất cực đại rơi vào tập kiểm tra làm phình phương sai hiệu số (`TW15-HGB`: $p_{\text{NB}}=0.1455$ Gini, $p_{\text{NB}}=0.1177$ $D_{\text{P10}}$; `TW19-HGB`: $p_{\text{NB}}=0.1615$, $p_{\text{NB}}=0.4925$) cho đến khi loại bỏ bồi thường kiểm tra lớn nhất ở Mục 6.2.

**Bảng 2.** *Đánh giá chính trên $20$ phân đoạn và $4$ lượt lặp OOF đối với tổn thất gốc chưa cắt trần dưới khôi phục cân bằng trên tập phát triển (`corr`, $S_{\text{unc}}$). Chữ đậm chỉ giá trị tốt nhất mỗi nhóm ngưỡng cắt; $p_{\text{NB}}$ kiểm định Gini phân đoạn ghép cặp với `FS-GLM` (`Ref.`) ở cùng ngưỡng (hiệu chỉnh Holm-12 áp dụng cho $12$ phép đối chiếu tăng cường).*

| Ngưỡng | Họ mô hình | Fold Gini (SD) | Fold $D_{\text{P10}}$ | Fold $D_{1.5}$ | OOF Gini (SD) | OOF $D_{\text{P10}}$ | $p_{\text{NB}}$ |
|---|---|---:|---:|---:|---:|---:|---:|
| $\infty$ | `FS-GLM`   | `0.4207 (0.0763)` | `1640.37` | `79.562` | `0.4207 (0.0079)` | `1640.00` | `Ref.` |
| $\infty$ | `TW15-GLM` | `0.4098 (0.0804)` | `1633.96` | `79.358` | `0.4116 (0.0118)` | `1633.60` | `0.3396` |
| $\infty$ | `TW19-GLM` | `0.4126 (0.0740)` | `1644.70` | `79.706` | `0.4122 (0.0082)` | `1644.33` | `0.3830` |
| $\infty$ | `FS-HGB`   | **`0.4468` (0.0786)** | **`1588.40`** | **`77.325`** | **`0.4494` (0.0067)** | **`1588.03`** | `0.0125` |
| $\infty$ | `TW15-HGB` | `0.4333 (0.0785)` | `1612.82` | `78.307` | `0.4349 (0.0034)` | `1612.46` | `0.2690` |
| $\infty$ | `TW19-HGB` | `0.4322 (0.0762)` | `1625.81` | `78.937` | `0.4314 (0.0060)` | `1625.44` | `0.2836` |
| `200k` | `FS-GLM`   | `0.4228 (0.0749)` | `1642.40` | `79.656` | `0.4218 (0.0084)` | `1642.02` | `Ref.` |
| `200k` | `TW15-GLM` | `0.4177 (0.0759)` | `1639.21` | `79.471` | `0.4199 (0.0083)` | `1638.84` | `0.3838` |
| `200k` | `TW19-GLM` | `0.4134 (0.0705)` | `1653.71` | `80.084` | `0.4127 (0.0088)` | `1653.33` | `0.2417` |
| `200k` | `FS-HGB`   | **`0.4457` (0.0785)** | **`1587.99`** | **`77.358`** | **`0.4484` (0.0082)** | **`1587.63`** | `0.0411` |
| `200k` | `TW15-HGB` | `0.4348 (0.0783)` | `1607.86` | `78.192` | `0.4365 (0.0047)` | `1607.50` | `0.2148` |
| `200k` | `TW19-HGB` | `0.4358 (0.0790)` | `1624.50` | `78.837` | `0.4354 (0.0037)` | `1624.13` | `0.1658` |
| `100k` | `FS-GLM`   | `0.4234 (0.0740)` | `1643.11` | `79.672` | `0.4223 (0.0071)` | `1642.73` | `Ref.` |
| `100k` | `TW15-GLM` | `0.4217 (0.0738)` | `1640.96` | `79.494` | `0.4228 (0.0067)` | `1640.59` | `0.7090` |
| `100k` | `TW19-GLM` | `0.4162 (0.0684)` | `1655.21` | `80.115` | `0.4145 (0.0078)` | `1654.83` | `0.3120` |
| `100k` | `FS-HGB`   | **`0.4479` (0.0775)** | **`1588.14`** | **`77.310`** | **`0.4502` (0.0068)** | **`1587.77`** | `0.0156` |
| `100k` | `TW15-HGB` | `0.4373 (0.0775)` | `1606.60` | `78.101` | `0.4389 (0.0064)` | `1606.24` | `0.1999` |
| `100k` | `TW19-HGB` | `0.4390 (0.0785)` | `1618.01` | `78.518` | `0.4409 (0.0061)` | `1617.65` | `0.0881` |
| `50k` | `FS-GLM`   | `0.4233 (0.0737)` | `1644.21` | `79.718` | `0.4221 (0.0065)` | `1643.83` | `Ref.` |
| `50k` | `TW15-GLM` | `0.4237 (0.0733)` | `1641.57` | `79.500` | `0.4243 (0.0056)` | `1641.19` | `0.9265` |
| `50k` | `TW19-GLM` | `0.4179 (0.0682)` | `1655.42` | `80.114` | `0.4158 (0.0068)` | `1655.03` | `0.4261` |
| `50k` | `FS-HGB`   | **`0.4483` (0.0779)** | **`1587.90`** | **`77.287`** | **`0.4512` (0.0068)** | **`1587.53`** | `0.0134` |
| `50k` | `TW15-HGB` | `0.4424 (0.0769)` | `1602.68` | `77.889` | `0.4446 (0.0058)` | `1602.33` | `0.0292` |
| `50k` | `TW19-HGB` | `0.4440 (0.0783)` | `1612.99` | `78.264` | `0.4461 (0.0030)` | `1612.63` | `0.0323` |

Cắt trần cũng làm thay đổi kết cục kiểm định giữa các họ mô hình và nhấn mạnh vì sao không nên đọc thứ hạng Gini một cách cô lập. Khi không cắt trần, phương sai giữa các phân đoạn giữ cả hai mô hình tăng cường một giai đoạn ở trên ngưỡng $p_{\text{NB}} = 0.05$ so với mô hình tuyến tính `FS-GLM` ($\Delta\text{Gini} = +0.0126$, $p_{\text{NB}} = 0.2690$ với `TW15-HGB`; $+0.0115$, $p_{\text{NB}} = 0.2836$ với `TW19-HGB`). Tại $c=50{,}000$, việc ghìm phần đuôi vừa nới rộng chênh lệch trung bình vừa giảm một nửa phương sai phân đoạn, đưa $p_{\text{NB}}$ chưa hiệu chỉnh xuống dưới $0.05$ cho `TW15-HGB` ($+0.0190$, $p_{\text{NB}} = 0.0292$) và `TW19-HGB` ($+0.0207$, $p_{\text{NB}} = 0.0323$), dù kiểm soát Holm–Bonferroni qua toàn bộ $12$ phép so sánh trong Bảng 2 giữ mức ý nghĩa họ $p_{\text{Holm}} \ge 0.1505$ ($0.2625$ cho `TW15/TW19-HGB` tại $50\text{k}$). Trong các mô hình tuyến tính, `TW15-GLM` kém hơn `FS-GLM` khi không cắt trần ($0.4116$ so với $0.4207$) và tại $200\text{k}$ ($0.4199$ so với $0.4218$), trước khi nhích lên dẫn trước về Gini OOF tại $100\text{k}$ ($0.4228$ so với $0.4223$) và $50\text{k}$ ($0.4243$ so với $0.4221$, chênh lệch $20$ phân đoạn $+0.0004$, $p_{\text{NB}}=0.9265$, $p_{\text{W}}=0.7562$) ngay cả khi độ lệch Poisson của nó xấu đi từ $1633.60$ lên $1641.19$ ($p_{\text{NB}}=0.7619$). Tương tự, `TW19-HGB` nhỉnh hơn `TW15-HGB` về Gini OOF tại $100\text{k}$–$50\text{k}$ ($0.4461$ so với $0.4446$, $+0.0017$ qua $20$ phân đoạn, $p_{\text{NB}}=0.6605$, $p_{\text{W}}=0.2305$) trong khi kém $10.30$ điểm về độ lệch Poisson ($1612.63$ so với $1602.33$). Diễn giải các pha đảo Gini song hành với độ lệch chuẩn tắc, rủi ro minimax và kiểm soát đa kiểm định hiệu chỉnh chồng chéo giúp tránh nhầm nhiễu ngẫu nhiên thành ưu thế cấu trúc.

### 6.2. Suy sụp gradient và bước nhảy trong cây phí thuần trực tiếp

Chẩn đoán tại Fold-0 của mô hình tăng cường phí thuần Poisson trực tiếp (`PP-HGB`, Phương trình (5) tại $p=1$) xác nhận trực diện hiện tượng suy sụp bước nhảy gradient đã dự báo. Với tốc độ học mặc định $0.10$ và $\lambda_2 = 0$ trên dữ liệu huấn luyện chưa cắt trần, `PP-HGB` dừng sớm chỉ sau $10$ vòng lặp với độ chệch tổng hợp chưa hiệu chuẩn $2.7139$, tỷ suất dự báo tối đa $838{,}205$, và đảo ngược thứ hạng thảm họa sau khi cân chỉnh tỷ lệ (`corr` Gini $-0.0624$, $D_{\text{P10}} = 3258.97$). Hoặc giảm nửa tốc độ học xuống $0.05$ ($75$ vòng lặp, `corr` Gini $0.5354$, $D_{\text{P10}} = 2480.72$) hoặc áp dụng ngưỡng cắt $200{,}000$ ($27$ vòng lặp ở $\text{lr}=0.10$, `corr` Gini $0.5279$, $D_{\text{P10}} = 2476.60$) đều loại bỏ được suy sụp này. Ngay cả ở $\text{lr}=0.05$ và $\lambda_2 = 100$, `PP-HGB` không cắt trần vẫn thua `FS-HGB` trên cùng tập kiểm tra Fold-0 ($D_{\text{P10}} = 2515.97$ so với $2326.55$), cho thấy vì sao sự tách biệt cấu trúc trong (6) bảo vệ `FS-HGB`.

Việc loại bỏ bồi thường kiểm tra lớn nhất (`drop1`) và năm bồi thường lớn nhất (`drop5`) trên toàn bộ $20$ phân đoạn và $4$ danh mục OOF tiếp tục xác nhận mức cải thiện của tăng cường Tweedie phản ánh khả năng phân chia rủi ro phần thân phân phối thực chất chứ không phải may mắn ở đuôi (Bảng 4). Khi bỏ bồi thường lớn nhất trên $20$ phân đoạn, mức giảm độ lệch Poisson $50\text{k}$-trừ-$\infty$ của `TW15-HGB` thu hẹp nhẹ về trị tuyệt đối từ $-10.14$ xuống $-9.95$ nhưng lại trở nên có ý nghĩa thống kê dưới kiểm định bảo thủ Nadeau–Bengio ($p_{\text{NB}} = 0.0204$) vì nhiễu ngoại lai giữa các phân đoạn đã biến mất. Trên bốn danh mục OOF đầy đủ sau khi loại bỏ top-$5$ bồi thường, `TW15-HGB` cải thiện đơn điệu cả về độ lệch phần thân ($1250.06 \to 1240.44$, Gini $0.3523 \to 0.3632$) lẫn độ lệch toàn danh mục ($1612.46 \to 1602.33$). Ngược lại, `FS-GLM` gần như đi ngang về độ lệch phần thân ($1257.85 \to 1256.36$), còn `TW15-GLM` chỉ cải thiện ở phần thân ($1276.95 \to 1257.48$) với cái giá làm xấu đi độ lệch toàn danh mục ($1633.60 \to 1641.19$).

### 6.3. Hiệu chuẩn danh mục, ranh giới tự hiệu chuẩn và rủi ro Minimax

> **Hình 3 (Biểu đồ `paper/figures/fig_bias_and_minimax.pdf`):** Quản trị hiệu chuẩn và rủi ro biểu phí cạnh tranh. (a) Độ chệch danh mục cấp độ phân đoạn ($20$ phân đoạn, `FS-HGB` và `TW15-HGB`): các biểu phí `raw` không hiệu chuẩn định giá thiếu một cách hệ thống các nghĩa vụ bồi thường gộp, trong khi `corr` và `auto` hiệu chuẩn trên dev đưa trung vị về gần $1.0$ nhưng vẫn giữ độ trải phần đuôi lớn giữa các phân đoạn ($\text{SD}\approx 0.26$). (b) Độ tổn thương Gini minimax trên ma trận chung $12$ biểu phí qua $4$ danh mục OOF: cắt trần giảm rủi ro hớt váng ở `TW15-HGB` một giai đoạn ($0.178 \to 0.140$) nhưng làm tăng độ tổn thương ở nhóm GLM tuyến tính ($0.226 \to 0.279$).

Hình 3 và Bảng 3 phơi bày ba cái bẫy hiệu chuẩn riêng biệt phát sinh khi áp dụng cắt trần mà thiếu quản trị tường minh:

**Bảng 3.** *Độ chính xác hiệu chuẩn và khả năng phân biệt ($20$ phân đoạn; giá trị trung bình và độ lệch chuẩn gộp qua toàn bộ $20 \times 6 = 120$ lượt đánh giá phân đoạn–họ mô hình dưới $S_{\text{unc}}$). Dưới `raw`, độ chệch tính trên tập kiểm tra cắt trần che lấp mức thiếu hụt nghiêm trọng của tổn thất gộp, trong khi PAVA đẳng điệu không ràng buộc (`auto`) làm phồng $D_{1.5}$ do gộp nhóm bằng không về sàn và hạ Gini trung bình ở mọi ngưỡng cắt.*

| Chế độ | Ngưỡng | Bias gộp (SD) | Bias Drop-1 (SD) | Cap Bias | $D_{\text{P10}}$ | $D_{1.5}$ | Fold Gini |
|---|---|---:|---:|---:|---:|---:|---:|
| `raw`  | $\infty$ | `0.8996 (0.1735)` | `0.9984 (0.1391)` | `0.8996` | `1622.42` | `78.70` | `0.4259` |
| `raw`  | `200k`   | `0.8282 (0.1388)` | `0.9203 (0.1031)` | `0.9329` | `1626.51` | `78.85` | `0.4284` |
| `raw`  | `100k`   | `0.7922 (0.1281)` | `0.8803 (0.0912)` | `0.9443` | `1628.69` | `78.91` | `0.4309` |
| `raw`  | `50k`    | `0.7520 (0.1176)` | `0.8356 (0.0796)` | `0.9522` | `1631.53` | `79.06` | `0.4333` |
| `corr` | $\infty$ | `1.0318 (0.2611)` | `1.1400 (0.2235)` | `1.0318` | `1624.34` | `78.87` | `0.4259` |
| `corr` | `200k`   | `1.0331 (0.2630)` | `1.1412 (0.2253)` | `1.1534` | `1625.94` | `78.93` | `0.4284` |
| `corr` | `100k`   | `1.0330 (0.2630)` | `1.1412 (0.2254)` | `1.2196` | `1625.34` | `78.87` | `0.4309` |
| `corr` | `50k`    | `1.0331 (0.2632)` | `1.1413 (0.2255)` | `1.2953` | `1624.13` | `78.80` | `0.4333` |
| `auto` | $\infty$ | `1.0305 (0.2586)` | `1.1385 (0.2199)` | `1.0305` | `1639.60` | `146.11` | `0.4197` |
| `auto` | `200k`   | `1.0329 (0.2619)` | `1.1411 (0.2237)` | `1.1533` | `1638.18` | `169.13` | `0.4210` |
| `auto` | `100k`   | `1.0335 (0.2623)` | `1.1418 (0.2244)` | `1.2203` | `1638.17` | `166.95` | `0.4252` |
| `auto` | `50k`    | `1.0340 (0.2639)` | `1.1422 (0.2256)` | `1.2963` | `1635.20` | `159.22` | `0.4276` |

**Mất cân bằng do dừng sớm không hiệu chuẩn kết hợp che khuất bằng mục tiêu cắt trần.** Ngay cả tại $c=\infty$, các mô hình `HGB` dừng sớm phá vỡ tính chất cân bằng danh mục chính tắc [15]: độ chệch `raw` OOF rơi xuống $0.871$ (`FS-HGB`), $0.781$ (`TW15-HGB`) và $0.733$ (`TW19-HGB`). Việc cắt trần ở mức $50{,}000$ kéo độ chệch `raw` trung bình $20$ phân đoạn trên cả sáu họ xuống còn $0.7520$ (thiếu hụt danh mục trung bình $-24.8\%$), trong khi `TW19-HGB` xuống tận $0.6594$ OOF (thiếu hụt $-34.1\%$). Tệ hơn, nếu thẩm định trên kết cục kiểm tra được cắt trần y hệt sẽ tạo ra ảo giác đủ phí: tại $c=50{,}000$, độ chệch `raw` trên tập kiểm tra cắt trần đạt trung bình $0.9950$ với `FS-GLM`, $0.9975$ với `TW15-GLM`, và $0.9714$ với `FS-HGB`. Dưới quy trình thẩm định ngây thơ ($S_{\text{cap}}$ + `raw`), `FS-HGB` thắng $20/20$ phân đoạn ở mọi ngưỡng cắt hữu hạn trong khi triển khai tỷ lệ cân bằng tổn thất gốc chỉ ở mức $0.8397$ xuống $0.7678$ (thiếu hụt $16.0\%$ tới $23.2\%$).

**Vì sao cân bằng vô hướng vượt trội PAVA đẳng điệu không ràng buộc trên phần đuôi dày đặc số không.** Phép nhân cân chỉnh trên tập thẩm định (`corr`) khôi phục cân bằng tổng hợp OOF về $0.9969$–$1.0006$ qua trung bình họ–ngưỡng cắt ($0.9945$–$1.0024$ qua từng lượt lặp lại, $\text{SD}\le 0.0024$) và giữ nguyên bất biến Gini Lorenz theo cấu trúc. Ngược lại, áp dụng tái hiệu chuẩn đẳng điệu PAVA không ràng buộc (`auto`) [16] — vốn được minh họa ban đầu trong mẫu trên mức độ bồi thường dương nghiêm ngặt — vào ngoài mẫu trên các phân đoạn thẩm định $133{,}780$ hợp đồng có tới $96.27\%$ không bồi thường làm suy giảm cả năng lực phân biệt lẫn độ lệch chuẩn tắc. Qua $20$ phân đoạn, `auto` hạ Gini gộp đồng hạng đi $0.0037$ tới $0.0088$ qua các ô họ–ngưỡng (`FS-HGB`: $0.4468 \to 0.4394$ không cắt trần; $0.4483 \to 0.4416$ ở $50\text{k}$), đẩy độ lệch Poisson trung bình theo ngưỡng tăng thêm $11.07$ tới $15.26$ điểm ($1624.34 \to 1639.60$ không cắt; biến thiên từng ô trải từ $-3.63$ trên `TW19-HGB` $50\text{k}$ đến $+27.62$ trên `TW15-GLM` không cắt), và làm nổ độ lệch Tweedie-$1.5$ ($77.29$–$80.12$ dưới `corr` so với $91.41$–$299.75$ giữa các trung bình ô của `auto`; trung bình theo ngưỡng $146.11$–$169.13$). Phân tách các dự báo OOF Rep. 0 qua toàn bộ $24$ cấu hình ô `S_unc` hé lộ đúng cơ chế: $94.1\%$–$110.0\%$ mức biến đổi độ lệch Tweedie-$1.5$ khởi phát tại *biên không bồi thường đuôi trái* (vượt $100\%$ ở các cấu hình mà vùng ngoài sàn cải thiện nhẹ độ lệch), nơi PAVA gộp các nhóm thẩm định rủi ro thấp nhất không có bồi thường về sàn mức phí $10^{-6}$ (`inf` `TW19-GLM`: $+498.43$ trong $+499.16$ độ lệch xuất phát từ $724$ hợp đồng bị gộp sàn có $11$ ca bồi thường trên tập kiểm tra, so với $+0.0024$ gần đầu mút trên) thông qua điểm cực $4 y \mu^{-0.5}$ của hàm độ lệch đơn vị $d_{1.5}(y,\mu)$.

**Phương sai tách một lần so với quản trị OOF và rủi ro Minimax.** Ngay cả với hệ số vô hướng `corr`, các phép chia $20\%$ đơn lẻ vẫn mang $\text{SD } 0.2611$–$0.2632$ ở độ chệch tập kiểm tra vì chia ngẫu nhiên làm dịch chuyển hợp đồng $4.08\text{M}$ giữa các phần. Ở $4$ phân đoạn mà bồi thường đó rơi vào $\mathcal{T}_{\text{te}}$ ($25.4\%$–$29.1\%$ tổn thất kiểm tra), độ chệch `corr` tụt xuống $0.6232$–$0.7861$ (trung bình $0.7063$); ở $4$ phân đoạn nó rơi vào $\mathcal{T}_{\text{dv}}$, hệ số $\kappa$ phình lên ($1.17$–$2.04$) và độ chệch kiểm tra nhảy vọt lên $1.3008$–$1.5213$ (trung bình $1.4193$); còn qua $12$ phân đoạn còn lại độ chệch dao động $0.7551$–$1.3638$ (trung bình $1.0127$). So sánh hai bộ chọn trên tập thẩm định trước hiệu chuẩn, $S_{\text{cap}}$ chỉ làm lật kiến trúc thắng cuộc so với $S_{\text{unc}}$ trong $3$, $1$, $1$ và $2$ trên $20$ phân đoạn tương ứng qua các ngưỡng $\infty$, $200\text{k}$, $100\text{k}$ và $50\text{k}$ ($p_{\text{NB}} > 0.73$ cho thiệt hại chéo giữa các họ), nhưng lựa chọn siêu tham số điều chuẩn nội bộ họ bất đồng tới $45\%$ số phân đoạn đối với `TW15-HGB` (biên độ $0$–$45\%$ qua các họ ở $50\text{k}$; $0$–$15\%$ khi không cắt; $0$–$25\%$ ở $200\text{k}$–$100\text{k}$) và $35\%$ với `FS-HGB` ở $50\text{k}$. Tổng hợp OOF xoay vòng triệt tiêu cơ học phương sai do vị trí chia tập ($\text{SD } \le 0.0024$; một mô hình nền tầm thường lấy trung bình tập phát triển đạt độ chệch OOF $0.99995$–$1.00036$ với $\text{SD}=0.00017$ nhưng độ lệch Poisson rất kém $1770.3$–$1780.0$), vì vậy cân bằng OOF chứng minh tính đối xứng phân hoạch chứ không đảm bảo đủ quỹ cho thảm họa năm tương lai. Cuối cùng, ma trận minimax chung $12$-biểu-phí của Frees–Meyers–Cummings (Bảng 4 và Hình 3b) xác nhận `inf:FS-HGB` thống trị ($0.0720$ Gini hai chiều lớn nhất), trong khi cắt trần giúp giảm $21.2\%$ độ phơi nhiễm lựa chọn bất lợi cho `TW15-HGB` ($0.1776 \to 0.1399$) nhưng lại *làm tăng* mức độ tổn thương minimax cho nhóm GLM (`TW15-GLM`: $0.2264 \to 0.2794$).

**Bảng 4.** *Độ nhạy phần đuôi ($4$-lượt OOF sau khi bỏ top-$1$ và top-$5$ bồi thường) và độ tổn thương Gini minimax chung $12$ biểu phí ($\max_{T \neq B} G(B,T)$ giữa các biểu phí không cắt trần và $50\text{k}$, chế độ `corr`).*

| Ngưỡng | Họ mô hình | Drop-1 Gini | Drop-1 $D_{\text{P10}}$ | Drop-5 Gini | Drop-5 $D_{\text{P10}}$ | $G_{\max}$ cùng ngưỡng | $G_{\max}$ toàn cục |
|---|---|---:|---:|---:|---:|---:|---:|
| $\infty$ | `FS-GLM`   | `0.3818` | `1422.18` | `0.3422` | `1257.85` | `0.2583` | `0.2701` |
| $\infty$ | `TW15-GLM` | `0.3706` | `1429.26` | `0.3299` | `1276.95` | `0.2264` | `0.2264` |
| $\infty$ | `TW19-GLM` | `0.3720` | `1435.06` | `0.3369` | `1278.56` | `0.2413` | `0.2468` |
| $\infty$ | `FS-HGB`   | **`0.4115`** | **`1379.02`** | **`0.3695`** | **`1227.42`** | **`0.0720`** | **`0.0720`** |
| $\infty$ | `TW15-HGB` | `0.3952` | `1404.65` | `0.3523` | `1250.06` | `0.1770` | `0.1776` |
| $\infty$ | `TW19-HGB` | `0.3920` | `1413.74` | `0.3511` | `1255.70` | `0.2053` | `0.2164` |
| `50k`    | `FS-GLM`   | `0.3860` | `1419.46` | `0.3449` | `1256.36` | `0.2764` | `0.2764` |
| `50k`    | `TW15-GLM` | `0.3871` | `1421.38` | `0.3471` | `1257.48` | `0.2794` | `0.2794` |
| `50k`    | `TW19-GLM` | `0.3795` | `1433.04` | `0.3451` | `1266.67` | `0.2947` | `0.2947` |
| `50k`    | `FS-HGB`   | **`0.4131`** | **`1377.75`** | **`0.3710`** | **`1226.74`** | **`0.0107`** | **`0.0859`** |
| `50k`    | `TW15-HGB` | `0.4059` | `1393.43` | `0.3632` | `1240.44` | `0.1381` | `0.1399` |
| `50k`    | `TW19-HGB` | `0.4070` | `1402.64` | `0.3644` | `1247.78` | `0.1811` | `0.1811` |

### 6.4. Phạm vi áp dụng và các giới hạn

Bốn ràng buộc giới hạn các kết luận trên: (i) cắt trần tổng tổn thất theo hợp đồng $\min(N_i S_i, c)$ đóng vai trò thay thế cho hạn mức hợp đồng theo từng vụ bồi thường; (ii) khi một hợp đồng bảo hiểm thực sự quy định mức trần trách nhiệm tại $c$, việc ước lượng $\mathbb{E}[\min(A_i, c)/E_i \mid X_i, E_i]$ chính là đại lượng mục tiêu chủ định; (iii) do thiếu dấu thời gian theo lịch và mã định danh chủ hợp đồng, kiểm định chéo xoay vòng đo lường phương sai chia phân đoạn thay vì lạm phát theo thời gian; và (iv) cấu hình cây $2\times 3$ sử dụng $15/100$ lá cho mức độ Gamma so với $15/200$ lá cùng $\lambda_2$ chưa co giãn cho Tweedie (để ngỏ cho nghiên cứu tương lai việc cân bằng dung lượng theo độ cong và hạn mức từng vụ), đồng thời lưu ý chỉ có $20$ hợp đồng vượt ngưỡng $200{,}000$.

---

## 7. Kết luận

Kiểm định chéo có kiểm soát trên $668{,}897$ hợp đồng cho thấy cắt trần tổng tổn thất theo hợp đồng tác động bất đối xứng giữa các bộ ước lượng trên lưới thực nghiệm này. Mô hình hai giai đoạn `FS-HGB` cô lập số đếm và bước Gamma chỉ tính trên hợp đồng có bồi thường khỏi sự co độ cong bởi các hợp đồng bằng không và khỏi méo bước Newton do tổn thất cực đoan, qua đó giữ vững vị trí dẫn đầu về khả năng phân biệt, độ lệch và ổn định minimax ở mọi ngưỡng cắt. Tăng cường Tweedie một giai đoạn cải thiện tại $c=50{,}000$ trên cả bốn lượt lặp lại (vượt ngưỡng $p_{\text{NB}} < 0.05$ trên độ lệch Poisson sau khi bỏ top-1 và khi đối chiếu với `FS-GLM`, dù các tương tác chéo kiến trúc và chênh lệch Gini hiệu chỉnh Holm vẫn chưa đạt ý nghĩa thống kê). Về mặt thực hành, chuyên gia định phí nên kết hợp cắt trần khi huấn luyện với cân bằng vô hướng trên tập phát triển thay vì PAVA không ràng buộc trên các phân đoạn $20\%$ dày đặc giá trị không, đồng thời căn chỉnh mục tiêu thẩm định theo tổn thất ghi nhận và tổng hợp các phân đoạn OOF. Các danh mục đa quốc gia, hạn mức theo từng vụ và mô hình ghép mảnh giá trị cực trị [11] là hướng mở cho nghiên cứu tiếp theo. Mã nguồn tái lập, kết quả $20$-phân-đoạn/OOF và bộ kiểm chứng được cung cấp tại https://github.com/VoDucNhatku/TAIMMA-2027-Actuarial-Capping (dữ liệu: `10.1371/journal.pone.0238000.s002`, SHA-256 `1aefa146...b207941`).

---

## Thuật ngữ (Glossary)

| Thuật ngữ gốc (English) | Bản dịch tiếng Việt | Giải thích ngắn |
|---|---|---|
| Policy-total loss capping | Cắt trần tổng tổn thất theo hợp đồng | Chặn tổng chi trả $A_i$ của một hợp đồng tại ngưỡng $c$: $\min(A_i, c)$ trước khi train. |
| Pure premium | Phí bảo hiểm thuần | Tỷ suất chi phí kỳ vọng trên mỗi đơn vị thời hạn phơi nhiễm $Y_i = A_i / E_i$. |
| Exposure ($E_i$) | Mức độ phơi nhiễm rủi ro | Thời hạn hiệu lực của hợp đồng (tính theo năm-hợp đồng). |
| Frequency–severity | Tần suất – mức độ | Tách dự báo thành 2 bước: số lần bồi thường $\times$ tiền bồi thường trung bình mỗi lần. |
| Tweedie regression | Hồi quy Tweedie ($p \in (1,2)$) | Mô hình 1 giai đoạn cho biến liên tục $\ge 0$ có nhiều giá trị $0$ (compound Poisson–Gamma). |
| Histogram gradient boosting | Tăng cường gradient biểu đồ tần suất | Thuật toán tăng cường cây quyết định rời rạc hóa biến đầu vào thành các ngăn (`HGB`). |
| Newton leaf step ($\gamma_m$) | Bước nhảy Newton tại lá | Giá trị cập nhật tại mỗi lá cây, bằng tổng gradient âm chia tổng Hessian quan sát cộng $\lambda_2$. |
| Observed Hessian ($h_i^{\text{obs}}$) | Đạo hàm bậc hai thực nghiệm | Độ cong cục bộ của hàm mất mát quyết định độ lớn bước nhảy và điểm chia nhánh cây. |
| Split-gain distortion | Méo mó độ lợi chia nhánh | Hiện tượng vài bồi thường cực lớn chi phối tiêu chuẩn tách nhánh trên toàn cây. |
| Portfolio balance | Cân bằng danh mục | Tổng phí dự báo $\sum E_i\hat{r}_i$ khớp với tổng bồi thường thực tế $\sum A_i$ ($B = 1.0$). |
| Scalar balance (`corr`) | Cân chỉnh vô hướng trên dev | Nhân toàn bộ dự báo với hằng số $\kappa_c$ tính trên tập thẩm định để $B = 1.0$. |
| Isotonic PAVA (`auto`) | Tái hiệu chuẩn đẳng điệu PAVA | Thuật toán đơn điệu phi tham số (*pool-adjacent-violators*) ánh xạ dự báo thô. |
| Zero-cohort floor pooling | Gộp nhóm bằng không về sàn | Lỗi của PAVA gộp nhóm không có bồi thường về mức sàn $10^{-6}$, gây gai $D_{1.5}$. |
| Bregman–Tweedie deviance | Độ lệch Bregman–Tweedie ($D_p$) | Thước đo sai số chuẩn tắc cho dữ liệu bảo hiểm ($D_{\text{P10}}$ khi $p=1$, $D_{1.5}$ khi $p=1.5$). |
| Ordered Lorenz Gini | Chỉ số Gini Lorenz có sắp xếp | Đo khả năng xếp hạng rủi ro của biểu phí từ thấp đến cao theo tỷ suất $\hat{r}_i$. |
| Tie-grouped Gini | Gini gộp đồng hạng | Cộng gộp $E_i, A_i$ ở các hợp đồng cùng mức phí dự báo để tránh phụ thuộc thứ tự dòng. |
| Two-way Gini $G(B,T)$ | Gini hai chiều / đối kháng | Đo mức độ biểu phí $T$ có thể hớt váng khách hàng tốt của biểu phí nền $B$. |
| Minimax vulnerability | Độ tổn thương cực đại tối thiểu | Rủi ro hớt váng tệ nhất $\max_{T\neq B} G(B,T)$ mà một biểu phí phải chịu trước mọi đối thủ. |
| Rotating OOF CV | Kiểm định chéo OOF xoay vòng | $4\times 5$ phân đoạn ghép lại thành $4$ dự báo ngoài tập đầy đủ cho $668{,}897$ hợp đồng. |
| Nadeau–Bengio test | Kiểm định Nadeau–Bengio | Kiểm định $t$ hiệu chỉnh phương sai cho sự chồng chéo dữ liệu giữa các phân đoạn CV. |
| Holm–Bonferroni control | Kiểm soát họ Holm–Bonferroni | Hiệu chỉnh $p$-value để chống dương tính giả khi kiểm định nhiều cặp cùng lúc. |
| Prospective covariates | Hiệp biến khai thác đầu kỳ | Chỉ dùng đặc trưng có trước khi cấp đơn, cấm dùng $N_i, S_i$ tương lai. |

---

## Tài liệu tham khảo (17 mục gốc)

1. Bengio, Y., Grandvalet, Y.: No Unbiased Estimator of the Variance of $K$-Fold Cross-Validation. *J. Mach. Learn. Res.* **5**, 1089–1105 (2004). https://www.jmlr.org/papers/v5/grandvalet04a.html
2. Denuit, M., Charpentier, A., Trufin, J.: Autocalibration and Tweedie-dominance for insurance pricing with machine learning. *Insurance: Mathematics and Economics* **101**, 485–497 (2021). DOI: 10.1016/j.insmatheco.2021.09.001
3. Frees, E.W., Meyers, G., Cummings, A.D.: Summarizing Insurance Scores Using a Gini Index. *J. Am. Stat. Assoc.* **106**(495), 1085–1098 (2011). DOI: 10.1198/jasa.2011.tm10506
4. Frees, E.W., Meyers, G., Cummings, A.D.: Insurance Ratemaking and a Gini Index. *J. Risk Insur.* **81**(2), 335–366 (2014). DOI: 10.1111/j.1539-6975.2012.01507.x
5. Friedman, J.H.: Greedy function approximation: A gradient boosting machine. *Ann. Stat.* **29**(5), 1189–1232 (2001). DOI: 10.1214/aos/1013203451
6. Garrido, J., Genest, C., Schulz, J.: Generalized linear models for dependent frequency and severity of insurance claims. *Insurance: Mathematics and Economics* **70**, 205–215 (2016). DOI: 10.1016/j.insmatheco.2016.06.006
7. Klugman, S.A., Panjer, H.H., Willmot, G.E.: *Loss Models: From Data to Decisions*. Wiley (2008). DOI: 10.1002/9780470391341
8. Nadeau, C., Bengio, Y.: Inference for the Generalization Error. *Machine Learning* **52**(3), 239–281 (2003). DOI: 10.1023/a:1024068626366
9. Ohlsson, E., Johansson, B.: *Non-Life Insurance Pricing with Generalized Linear Models*. Springer Berlin Heidelberg (2010). DOI: 10.1007/978-3-642-10791-7
10. Pedregosa, F. et al.: Scikit-learn: Machine Learning in Python. *J. Mach. Learn. Res.* **12**(85), 2825–2830 (2011). https://jmlr.org/papers/v12/pedregosa11a.html
11. Reynkens, T., Verbelen, R., Beirlant, J., Antonio, K.: Modelling censored losses using splicing: A global fit strategy with mixed Erlang and extreme value distributions. *Insurance: Mathematics and Economics* **77**, 65–77 (2017). DOI: 10.1016/j.insmatheco.2017.08.005
12. scikit-learn developers: Tweedie Regression on Insurance Claims (2026). [Tài liệu chính thức scikit-learn](https://scikit-learn.org/stable/auto_examples/linear_model/plot_tweedie_regression_insurance_claims.html) (`plot_tweedie_regression_insurance_claims.html`)
13. Smyth, G.K., Jørgensen, B.: Fitting Tweedie's Compound Poisson Model to Insurance Claims Data: Dispersion Modelling. *ASTIN Bulletin* **32**(1), 143–157 (2002). DOI: 10.2143/ast.32.1.1020
14. Su, X., Bai, M.: Stochastic gradient boosting frequency-severity model of insurance claims. *PLOS ONE* **15**(8), e0238000 (2020). DOI: 10.1371/journal.pone.0238000
15. Wüthrich, M.V.: Bias regularization in neural network models for general insurance pricing. *Eur. Actuar. J.* **10**(1), 179–202 (2020). DOI: 10.1007/s13385-019-00215-z
16. Wüthrich, M.V., Ziegel, J.: Isotonic Recalibration under a Low Signal-to-Noise Ratio. *Scand. Actuar. J.* **2024**(3), 279–299 (2024). DOI: 10.1080/03461238.2023.2246743
17. Yang, Y., Qian, W., Zou, H.: Insurance Premium Prediction via Gradient Tree-Boosted Tweedie Compound Poisson Models. *J. Bus. Econ. Stat.* **36**(3), 456–470 (2018). DOI: 10.1080/07350015.2016.1200981
