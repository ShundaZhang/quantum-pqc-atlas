"""Illustrated, bilingual prerequisites and worked ML-KEM / ML-DSA examples."""
from html import escape
from learning_content import math, p, table, translator
from lesson_figure import figures


def title(anchor, label):
    return f'<h3 id="{anchor}">{escape(label)}</h3>'


def tiles(label, *items):
    cells=''.join(f'<li><strong>{escape(k)}</strong><span>{escape(v)}</span></li>' for k,v in items)
    return f'<figure class="module-figure"><figcaption>{escape(label)}</figcaption><ol class="module-tiles">{cells}</ol></figure>'


def link_row(*items):
    return '<div class="algorithm-quicklinks">'+''.join(
        f'<a href="#{key}">{escape(label)}</a>' for key,label in items)+'</div>'


def basics(lang):
    t=translator(lang)
    row=title('module-lattice',t('The common starting point: a noisy public equation','共同起点：一组公开、带误差的方程'))
    row+=link_row(('mlkem-rounding',t('ML-KEM: recover the bit','ML-KEM：读回原来的位')),
                  ('mldsa-buckets',t('ML-DSA: recover the commitment bucket','ML-DSA：找回承诺所在的桶')))
    row+=p(t(
        'A lattice is a set of integer combinations of independent basis vectors. For b₁=(3,1) and b₂=(1,2), the coefficient pair (2,−1) gives the lattice point (5,0). SVP asks for a shortest nonzero vector; CVP asks for a lattice point nearest a target. The picture helps with intuition, but implementations manipulate coefficients, not a list of lattice points.',
        '格是由独立基向量的整数线性组合得到的点集。比如 b₁=(3,1)、b₂=(1,2)，取系数 (2,−1) 就得到格点 (5,0)。SVP 问最短的非零向量，CVP 问距离目标最近的格点。这个几何视角帮助理解；实现并不枚举格点，而是处理系数。'))
    row+=figures(lang,('module-lwe-equation',t('LWE: what is public and what stays secret','LWE：什么公开，什么保密'),
        t('The blue side supplies A; red and amber show the hidden small values. “Large” in the figure contrasts with bounded secrets: A is sampled over the whole residue space, not from a large-only subset.',
          '蓝色对应公开 A，红色和黄色对应隐藏的小系数。图中“随机大数”是相对于小秘密而言：A 从整个剩余类空间取值，并不排除小数。')))
    row+=math('A = [[4, 7], [2, 5]],  s = [2, 3]ᵀ,  e = [1, −1]ᵀ\nAs = [29, 19]ᵀ;  t = As + e = [30, 18]ᵀ   (mod 97)')
    row+=p(t(
        'Without the error, this A is invertible modulo 97 and a direct solve returns s. With the error, treating t as exact solves a different system. At real parameters, search-LWE asks to recover a secret; decision-LWE asks to distinguish noisy samples from uniform. A few toy equations with tiny secrets provide no evidence of hardness.',
        '没有误差时，A 在模 97 下可逆，直接解方程就得到 s。有了误差，把 t 当成精确值会解出另一个系统。在真实参数下，搜索 LWE 要恢复秘密，判定 LWE 要区分带噪样本与均匀随机值。几个参数很小的方程不代表它们很难解。'),
        t('SIS instead gives A and asks for a nonzero short z with Az=0 mod q. For example [2,3]·[3,−2]ᵀ=0 mod 17. The norm bound is essential; arbitrary modular solutions are not what SIS asks for. The standard security analysis uses module assumptions and variants; this toy relation is not a recipe for forging an ML-DSA signature.',
          'SIS 则给定 A，要求找到非零且短的 z，使 Az=0 mod q。例如 [2,3]·[3,−2]ᵀ=0 mod 17。必须限制范数；求任意模方程解不是 SIS。标准的安全分析涉及模格上的假设及其变体，不能把这个小等式当成 ML-DSA 伪造条件。'))
    row+=tiles(t('One notation, three kinds of operands','同一个矩阵记号，三种不同的运算对象'),
        ('LWE',t('Matrix and vector entries are residues in ℤq.','矩阵和向量的每个元素是 ℤq 中的模整数。')),
        ('Ring-LWE',t('One ring element is a whole polynomial in Rq.','一个环元素就是 Rq 中的一整个多项式。')),
        ('Module-LWE',t('A and s have multiple polynomial entries: multiply in Rq, then sum.','A、s 由多个多项式组成：先在 Rq 里相乘，再求和。')))
    row+=p(t(
        'Both standards use Rq = ℤq[x]/(x²⁵⁶+1), so each entry has 256 coefficients and x²⁵⁶ folds back as −1. The moduli and matrix shapes are different. In particular, ML-KEM-768 has a 3×3 matrix; its nine cells are polynomials (2,304 coefficients), not a dense 768×768 table of independently sampled scalars.',
        '两套标准都用 Rq = ℤq[x]/(x²⁵⁶+1)，所以每个元素有 256 个系数，x²⁵⁶ 折回为 −1。两者的模数和矩阵形状不同。以 ML-KEM-768 为例，A 是 3×3 的矩阵，九个格子各装一个多项式（共 2,304 个系数），不是一张独立采样的 768×768 标量表。'))
    row+=table([t('Illustrative parameter set','代表参数组'),'q',t('A shape in Rq','A 的环元素形状'),t('What the public key stores','公钥实际存什么')],[
        ['ML-KEM-768','3329','3 × 3',t('ρ and encoded NTT-domain t̂','ρ 与编码后的 NTT 域 t̂')],
        ['ML-DSA-65','8380417','6 × 5',t('ρ and encoded high part t₁','ρ 与编码后的高位 t₁')],
    ])
    row+=matrix_picture(lang)
    row+=p(t(
        'To compute polynomial products, a reference can sum coefficient products and fold terms at degree 256 with a minus sign. Fast implementations use the number-theoretic transform (NTT) for the same ring product. ML-KEM’s modulus has 256th but not 512th primitive roots, so NTT multiplication works on pairs representing quadratic factors rather than 256 independent scalar products. ML-DSA’s modulus supports the 512th root used by its full transform. SHAKE-based expansion, sampling, transforms and byte packing are distinct operations; shared ideas do not make data formats interchangeable.',
        '做多项式乘法时，可以先卷积，再把次数达到 256 的项变号折回。快速实现用数论变换（NTT）计算同一个环乘积。ML-KEM 的模数有 256 次本原单位根但没有 512 次，因此 NTT 域按二次因子对应的系数对相乘，并非 256 个独立标量逐点乘。ML-DSA 的模数支持其完整变换所需的 512 次本原单位根。用 SHAKE 扩展种子、采样、变换和打包是不同步骤；思想相同不代表字节格式通用。'))
    return f'<div class="module-lesson">{row}</div>'


def matrix_picture(lang):
    t=translator(lang)
    label=t('ML-KEM-768: count polynomials, not individual coefficients',
            'ML-KEM-768：数的是多项式格子，不是单个系数')
    grid=lambda rows,cols,symbol: ''.join(
        f'<code>{symbol}<sub>{i+1}{j+1 if cols>1 else ""}</sub></code>'
        for i in range(rows) for j in range(cols))
    return f"""<figure class="module-figure">
      <figcaption>{label}</figcaption>
      <div class="module-matrix" aria-label="{t('Three by three matrix times a three-entry vector yields a three-entry vector plus noise','三乘三矩阵乘三项向量，得到三项向量，再加误差')}" role="img">
        <div><b>A</b><div class="module-cells module-cells-3">{grid(3,3,'a')}</div><small>3 × 3</small></div>
        <span>·</span>
        <div><b>s</b><div class="module-cells">{grid(3,1,'s')}</div><small>3 × 1</small></div>
        <span>+</span>
        <div><b>e</b><div class="module-cells">{grid(3,1,'e')}</div><small>3 × 1</small></div>
        <span>=</span>
        <div><b>t</b><div class="module-cells">{grid(3,1,'t')}</div><small>3 × 1</small></div>
      </div>
      <p>{t('Every filled cell is a polynomial: for instance t₁ = a₁₁s₁ + a₁₂s₂ + a₁₃s₃ + e₁, with three polynomial products. Indices in this picture are 1-based.',
             '每个色块都是一个多项式。例如 t₁ = a₁₁s₁ + a₁₂s₂ + a₁₃s₃ + e₁，含三次多项式乘法。图中的下标从 1 开始。')}</p>
    </figure>"""


def meter(lang, name):
    t=translator(lang)
    if name=='kem':
        label=t('Residual error ε','残差 ε')
        bounds=(-1000,1000,0)
        ends=('665','2665')
        start=t('1665 → bit 1','1665 → 比特 1')
        left=t('Decodes to 0','判为 0')
        right=t('Decodes to 0','判为 0')
        middle=t('Decodes to 1','判为 1')
        legend=t('This window shows the bit-1 region and the adjacent parts of the bit-0 region. The axis displays the observed coefficient.',
                 '轴上显示实际读到的系数。这段窗口包括整个比特 1 判定区及两边相邻的比特 0 判定区。')
    else:
        label=t('Add a displacement to 1248','给 1248 加一个偏移')
        bounds=(-30,30,7)
        ends=('1218','1278')
        start=t('1255 → bucket 13','1255 → 桶 13')
        left=t('Bucket 12','桶 12')
        right=t('Bucket 13','桶 13')
        middle=''
        legend=t('Toy decimal rounding to nearest hundred. The boundary is 1250 (ties go up here). The right bucket does not match the original one.',
                 '教学用十进制就近取整：1250 是边界（恰好一半时向上）。右边的桶和原值所在桶不一致。')
    low,high,value=bounds
    return f'''<div class="module-meter" data-module-model="{name}">
      <div class="module-track module-track-{name}" aria-hidden="true">
        <div class="module-slices"><span>{left}</span>{f'<span>{middle}</span>' if middle else ''}<span>{right}</span></div>
        <span class="module-pin"></span>
      </div>
      <div class="module-ends"><span>{ends[0]}</span><span>{ends[1]}</span></div>
      <p>{legend}</p>
      <div class="module-controls">
        <label for="module-slider-{name}">{label}</label>
        <input id="module-slider-{name}" type="range" min="{low}" max="{high}" value="{value}" data-module-slider disabled>
        <output for="module-slider-{name}" data-module-delta>{value:+d}</output>
      </div>
      <output class="module-result" data-module-readout aria-live="polite">{start}</output>
    </div>'''


def kem(lang):
    t=translator(lang)
    row=title('mlkem-rounding', t('From noisy arithmetic to a recovered bit','从带噪运算到读回一个比特'))
    row+=link_row(('module-lattice',t('Shared module-lattice background','回看共同的模格入门')),
                  ('mlkem-encoding',t('From coefficients to a packet','从系数到报文')),
                  ('mlkem-compare',t('Two outcomes of decapsulation','解封装的两种结果')))
    row+=figures(lang,('mlkem-kpke-exchange',t('The inner K-PKE round trip','内部 K-PKE 的一次往返'),
        t('M denotes the encoded message polynomial. Bob publishes the key; Alice transmits the ciphertext. This is the uncompressed teaching flow: FIPS 203 rebuilds A from a seed and packs compressed u and v. In full ML-KEM the encapsulator generates m internally; the application does not supply a plaintext to be encrypted.',
          'M 代表已编码的消息多项式。Bob 发布公钥，Alice 发送密文。这是省略压缩的教学流程：FIPS 203 从种子重建 A，并对 u、v 压缩和打包。完整 ML-KEM 的 m 由封装方在内部生成，不是应用要加密的业务明文。')))
    row+=math('v − sᵀu\n= (As + e)ᵀr + e₂ + Encode(m) − sᵀ(Aᵀr + e₁)\n= Encode(m) + eᵀr + e₂ − sᵀe₁')
    row+=p(t(
        'The large term cancels because both sides contain the same product sᵀAᵀr. The remaining noise is not zero. FIPS 203 maps each internal message bit to 0 or 1665 modulo 3329, then reads it back via Compress₁. The decoded value is 1 for residues 833 through 2496. Compression/decompression of u and v can add more error; the slider changes the total displacement of one coefficient, not the algorithm’s noise distribution.',
        '大项能抵消，是因为两边都含同一个乘积 sᵀAᵀr，但残差并不为零。FIPS 203 把每个内部消息位映射到模 3329 的 0 或 1665，读回时用 Compress₁；剩余类 833 到 2496 会判为 1。u、v 的压缩与解压还会引入误差；滑块只调一个系数上的总偏移，不模拟算法的噪声分布。'))
    row+=meter(lang,'kem')
    row+=title('mlkem-encoding',t('What ML-KEM-768 actually sends','ML-KEM-768 真正传输什么'))
    row+=p(t(
        'Think of t and s as vectors of three polynomials, u as another three-polynomial vector, and v as just one polynomial. One encoded 32-byte internal message supplies the 256 bits of that v-side message term. The standard samples short coefficients using centered binomial distributions and uses rejection sampling on expanded bytes to generate uniform public matrix entries. These two kinds of sampling serve different roles.',
        't、s、u 都各有三个多项式，v 只有一个。32 字节的内部消息正好提供 v 那一项所需的 256 个消息位。规范从中心二项分布取小系数，另对扩展后的字节做拒绝采样以得到均匀的公开矩阵元素；两类采样用途不同。'))
    row+=table([t('Object','对象'),t('Layout · ML-KEM-768','组成 · ML-KEM-768'),t('Bytes','字节')],[
        ['ek',t('3 encoded t̂ polynomials at 12 bits/coefficient + 32-byte ρ','3 个 t̂ 多项式，每系数 12 位；另加 32 字节 ρ'),'1184'],
        ['dk',t('Encoded ŝ + ek + H(ek) + rejection seed z','编码后的 ŝ + ek + H(ek) + 隐式拒绝种子 z'),'2400'],
        ['c',t('3 compressed u polynomials at 10 bits/coefficient + 1 v at 4 bits/coefficient','3 个压缩 u 多项式，每系数 10 位；1 个 v 多项式，每系数 4 位'),'1088'],
        ['K',t('Locally held shared secret; not sent','本地持有的共享秘密，不传输'),'32'],
    ])
    row+=title('mlkem-compare',t('Decapsulation checks the ciphertext, not just the decoded message','解封装检查的是密文，不只是解出的消息'))
    row+=tiles(t('From internal m to the selected 32-byte key','从内部消息 m 到最终选中的 32 字节密钥'),
        (t('Encapsulate','封装'),t('Sample m; derive (K, r) = G(m ‖ H(ek)), then create c with K-PKE and r. Return (K, c).','随机取 m，由 G(m ‖ H(ek)) 派生 (K, r)，用 K-PKE 和 r 生成 c，返回 (K, c)。')),
        (t('Decode and reconstruct','解码、重构'),t('From c recover m′. With the same key binding derive (K′, r′), then reconstruct c′.','从 c 恢复 m′；用相同的公钥绑定派生 (K′, r′)，再重构 c′。')),
        (t('Select a secret','选择密钥'),t('If the received c equals c′, keep K′; otherwise select J(z ‖ c). No validity bit is returned for this internal comparison.','若收到的 c 与 c′ 一致，保留 K′；否则选择 J(z ‖ c)。内部比较不额外返回有效位。')))
    row+=p(t(
        'Here r is the byte string for K-PKE encryption randomness, not the short vector written r in the algebra above. G is SHA3-512, H is SHA3-256 and J yields 32 bytes from SHAKE256. The public API still checks encodings and lengths. An implementation must not expose the internal comparison via secret-dependent behavior; use a vetted implementation rather than a teaching model.',
        '这里的 r 是给 K-PKE 的加密随机字节串，不是上面代数式中同名的短向量。G 为 SHA3-512，H 为 SHA3-256，J 从 SHAKE256 输出 32 字节。外层接口仍须检查编码与长度，实现也不能通过秘密相关行为暴露内部比较；生产环境应使用经审核的实现。'))
    return f'<div class="module-lesson">{row}</div>'


def dsa(lang):
    t=translator(lang)
    row=title('mldsa-buckets',t('Why hash a bucket instead of the exact commitment?','为什么哈希的是“高位桶”，不是精确的承诺？'))
    row+=link_row(('module-lattice',t('Shared module-lattice background','回看共同的模格入门')),
                  ('mldsa-rejection',t('Why retry?','为什么要重试？')),
                  ('mldsa-hint',t('What does Hint repair?','Hint 修正什么？')))
    row+=tiles(t('Fiat–Shamir with aborts in one picture','一图读懂带拒绝的 Fiat–Shamir'),
        (t('Commit','承诺'),t('Mask with a fresh y. Compute w=Ay and retain w₁=HighBits(w).','用新掩码 y 计算 w=Ay，提取 w₁=HighBits(w)。')),
        (t('Challenge','挑战'),t('Hash the message representative μ together with encoded w₁ to get c̃. Expand c̃ to the sparse polynomial c.','把消息代表值 μ 和编码后的 w₁ 一起哈希得到 c̃，再展开成稀疏多项式 c。')),
        (t('Respond','响应'),t('Compute z=y+cs₁. If required bounds fail, discard this attempt. Otherwise send (c̃,z,h).','计算 z=y+cs₁；不满足规定边界就丢掉本轮，否则发送 (c̃,z,h)。')))
    row+=p(t(
        'If the verifier had full t=As₁+s₂ it would compute Az−ct=w−cs₂. That is close to w, not identical. Quantization makes the challenge stable when the residual does not cross a bucket boundary. The interactive example rounds to the nearest hundred to make the boundary visible; FIPS 204 uses its coefficient-wise decomposition modulo q, not decimal digits.',
        '若验证者有完整的 t=As₁+s₂，算出的也是 Az−ct=w−cs₂，只接近 w，不会完全相等。量化后，残差不跨界时就能复算同一个挑战。下面用就近取整到百位画出桶边界；FIPS 204 用模 q 的逐系数分解，不是十进制取位。'))
    row+=meter(lang,'dsa')
    row+=title('mldsa-rejection',t('Why the signer sometimes starts over','为什么签名者有时要重来'))
    row+=p(t(
        'Toy model: let y be uniform on the 21 integers from −10 to 10. Adding a secret-dependent shift δ with |δ| ≤3 moves its support. Keeping only z in the common interval [−7,7] leaves each of its 15 values equally likely after conditioning, for every permitted δ. This is intuition for why publishing every response leaks more than publishing only accepted responses; it is not the proof for ML-DSA.',
        '玩具模型：y 在 −10 到 10 的 21 个整数中均匀取值。加上与私钥相关的偏移 δ（|δ|≤3）后，取值范围会移动。只接受公共区间 [−7,7] 的 z，对于所有允许的偏移，这 15 个值在“已接受”的条件下仍等概率。这是拒绝采样为何能消除偏移影响的直觉，不是 ML-DSA 的完整证明。'))
    row+=table([t('Shift δ','偏移 δ'),t('All z if no rejection','不拒绝时 z 的范围'),t('Accepted z','接受的 z')],[
        ['−3','[−13, 7]','[−7, 7]'],['0','[−10, 10]','[−7, 7]'],['+3','[−7, 13]','[−7, 7]'],
    ])
    row+=p(t(
        'The real signer checks the response norm against γ₁−β and the low part of w−cs₂ against γ₂−β; it also checks c·t₀ and limits hint weight to ω. FIPS 204 Table 1 gives average loop repetitions 4.25 / 5.10 / 3.85 for ML-DSA-44 / -65 / -87. These are not per-message times or fixed limits. Verification has no signing retry loop.',
        '真实签名者检查响应范数是否小于 γ₁−β、w−cs₂ 的低位范数是否小于 γ₂−β，还会检查 c·t₀，并限制 hint 中 1 的个数不超过 ω。FIPS 204 表 1 给出的平均循环次数为 4.25／5.10／3.85，对应 ML-DSA-44／-65／-87；这些不是单次耗时，也不是固定上限。验签没有签名这样的重试循环。'))
    row+=title('mldsa-hint',t('Hint recovers a bucket, not the secret low bits','Hint 找回的是桶，不是私钥低位'))
    row+=math('t = 2¹³·t₁ + t₀                         (Power2Round)\nv = Az − c·2¹³·t₁ = w − cs₂ + ct₀\nh = MakeHint(−ct₀, v)\nw₁′ = UseHint(h, v)')
    row+=p(t(
        'There are two different decompositions. Power2Round splits t at 2¹³ so the public key only needs t₁. HighBits and LowBits split the commitment-side coefficients using the parameter-dependent step 2γ₂. The signer already keeps the bucket of w−cs₂ stable relative to w with the low-bit check; the hint compensates for the additional ct₀ term introduced by public-key rounding.',
        '这里有两种不同的分解。Power2Round 用 2¹³ 拆 t，公钥只需 t₁；HighBits／LowBits 用与参数有关的步长 2γ₂ 拆承诺侧的系数。签名者先用低位检查保证 w−cs₂ 与 w 同桶；hint 再补偿公钥舍入带来的额外 ct₀ 项。'))
    row+=tiles(t('A one-coefficient hint example (decimal buckets)','一个系数的 Hint 示例（十进制桶）'),
        (t('Signer’s bucket','签名者所在的桶'),t('w=1248; subtract cs₂=3 to get 1245. Both round to bucket 12.','w=1248，减去 cs₂=3 得 1245；两者仍在桶 12。')),
        (t('Verifier’s uncorrected value','验签者未修正的值'),t('Add ct₀=10: v=1255. That rounds to bucket 13, whose center is 1300.','加 ct₀=10 得 v=1255，落在中心为 1300 的桶 13。')),
        (t('Use the hint','使用提示位'),t('The hint signals a crossing. v lies on the low side of bucket 13, so move one bucket down to 12. No one learns ct₀=10 from the one bit alone.','提示位说明跨了桶；v 在桶 13 的低侧，向下一格回到 12。单靠这一位，无法读出 ct₀=10。')))
    row+=p(t(
        'The verifier rebuilds c from c̃, uses h to reconstruct w₁′, and recomputes the challenge seed from μ and w₁′; it also checks the response norm and the decoded hint. μ binds the public-key hash and the correctly formatted message, including context as defined by the signing interface. Pure ML-DSA and HashML-DSA use distinct formatting. For ML-DSA-65 an encoded signature has 48 bytes of c̃, 3,200 bytes of z and 61 bytes of h: 3,309 bytes total.',
        '验签方由 c̃ 重建 c，用 h 恢复 w₁′，再用 μ 和 w₁′ 重算挑战种子，同时检查响应范数与解码后的 hint。μ 绑定公钥哈希及按接口格式化的消息（含上下文）；Pure ML-DSA 和 HashML-DSA 的格式不同。以 ML-DSA-65 为例，签名由 48 字节 c̃、3,200 字节 z 和 61 字节 h 组成，总计 3,309 字节。'))
    return f'<div class="module-lesson">{row}</div>'
