"""Prerequisite bridges for the guide, experiment page and PQC overview."""
from hashlib import sha256
from html import escape
from pathlib import Path
import re

from learning_content import math, p, table, translator
from lesson_figure import figures


def block(anchor,title,body):
    return (f'<div class="depth-block foundation-lesson" id="{anchor}">'
            f'<h3>{escape(title)}</h3>{body}</div>')


def grid(label, *items):
    return f'<div class="foundation-grid" role="group" aria-label="{escape(label)}">' + ''.join(
        f'<div><b>{escape(title)}</b><span>{escape(desc)}</span></div>' for title,desc in items) + '</div>'


def output_evidence(lang):
    t=translator(lang)
    body=p(t(
        'A ket describes preparation, a basis defines the question, and a shot produces one classical outcome. In the Z (computational) basis, |+⟩ and |−⟩ both give 0 or 1 with equal probability. In the X basis they give opposite outcomes with certainty. An X-basis measurement can be built by applying H, then measuring in Z. Relative phase matters; a phase multiplying the whole state does not change any measurement statistics.',
        '右矢描述怎样准备状态，测量基决定要问什么，一次测量只给一个经典结果。用 Z 基（计算基）测 |+⟩ 和 |−⟩，0、1 都等概率；改用 X 基，两态各自确定地给出相反结果。实现 X 基测量可以先加 H，再按 Z 基读出。相对相位有意义，乘在整个量子态上的共同相位不会改变测量统计。'))
    body+=figures(lang,
        ('measurement-wire',t('Measurement changes the type of output','测量改变了输出的类型'),
         t('A quantum wire goes in; a classical outcome comes out.','进去的是量子线路，出来的是经典结果。')),
        ('one-shot',t('One shot cannot read a vector of amplitudes','一次测量读不出一列振幅'),
         t('Even when interference makes the correct answer likely, one shot still samples an outcome rather than reporting its amplitude.','即使干涉提高了正确答案的概率，一次测量仍是采样，不会报告振幅。')))
    body+=p(t(
        'Bell example: prepare |Φ⁺⟩=(|00⟩+|11⟩)/√2 and compare it with a classical mixture that chooses 00 or 11 with probability ½ each. Their Z-basis histograms agree. Measure both qubits in X instead (H on both, then Z), and the statistics differ. This is a check of phase coherence for these two models, not a device-independent entanglement certification test.',
        'Bell 例子：制备 |Φ⁺⟩=(|00⟩+|11⟩)/√2，再与一个各以 ½ 概率选 00、11 的经典混合态比较。它们的 Z 基直方图完全相同。给两个比特都加 H 再按 Z 基测量，相当于改在 X 基测量，统计就不同了。这个例子用于区分两种模型的相干性，不等于做设备无关的纠缠认证。'))
    body+=table([t('Model','模型'),t('Z: same outcomes','Z 基：两位相同'),t('X: same outcomes','X 基：两位相同')],[
        [t('Ideal |Φ⁺⟩','理想 |Φ⁺⟩'),'1','1'],
        [t('Classical mixture ½|00⟩⟨00| + ½|11⟩⟨11|','经典混合态 ½|00⟩⟨00| + ½|11⟩⟨11|'),'1','½']])
    body+=p(t(
        'In the density matrix the two models share the diagonal entries in Z. Only the pure Bell state has the off-diagonal terms |00⟩⟨11|/2 and |11⟩⟨00|/2. With N independent ideal shots of a yes/no event with probability p, the standard deviation of the observed fraction is √(p(1−p)/N). At p=½ and N=1000 this is about 1.58 percentage points; a missing low-probability bit string does not prove its probability is zero.',
        '在密度矩阵里，两种模型的 Z 基对角线相同。只有纯 Bell 态有 |00⟩⟨11|/2 与 |11⟩⟨00|/2 两项非对角元素。若某事件概率为 p，做 N 次独立理想测量，其出现比例的标准差是 √(p(1−p)/N)。p=½、N=1000 时约为 1.58 个百分点；没有采到某个低概率比特串，不代表它的概率一定为零。'))
    return block('measurement-evidence',t('What a histogram can and cannot tell you','一张测量直方图能说明什么？'),body)


BB84_ROUNDS = [
    # sender basis, sender bit, receiver basis, observed bit
    ('Z',0,'Z',0),('X',1,'Z',1),('Z',1,'Z',1),('X',1,'X',1),
    ('Z',0,'X',0),('X',0,'Z',1),('X',1,'X',1),('Z',1,'X',0),
]
BB84_SAMPLE = {3, 7}


def bb84(lang):
    t=translator(lang)
    body=grid(t('BB84 preparation bases','BB84 的两套制备基'),
        ('Z',t('0 → |0⟩; 1 → |1⟩','0 → |0⟩；1 → |1⟩')),
        ('X',t('0 → |+⟩; 1 → |−⟩','0 → |+⟩；1 → |−⟩')))
    body+=p(t(
        'Each basis is a different way to encode the same two bit values. In the ideal model a correct-basis measurement recovers the bit; a measurement in the other basis gives a uniformly random result. Compare the X preparation |+⟩ measured in Z with a Z preparation |0⟩ measured in Z.',
        '两套基是同样两个比特值的两种编码。理想情况下选对基就读出原比特；用另一套基测量则得到均匀随机的结果。对比用 Z 基测 X 基制备的 |+⟩，与用 Z 基测 Z 基制备的 |0⟩。'))
    body+=table([t('Round','轮次'),t('Alice · basis, bit','Alice · 基、位'),t('Bob · basis, result','Bob · 基、结果'),t('After comparing bases','公开比较测量基后')],[
        [str(i),f'{a}, {x}',f'{b}, {y}',t('Discard','丢弃') if a!=b else t('Disclose for test','公开用于抽检') if i in BB84_SAMPLE else t('Keep private','保密保留')]
        for i,(a,x,b,y) in enumerate(BB84_ROUNDS,1)])
    body+=p(t(
        'The two parties disclose the bits in rounds 3 and 7 as a test sample and discard those revealed bits; 0 of 2 disagree. Only rounds 1 and 4 remain as candidate key material (01). This table is deliberately too small for a security conclusion. A real protocol uses a random test sample and a finite-size bound on leakage; abort if the bound is unacceptable, then reconcile errors and use privacy amplification to produce a shorter key. Agreement and secrecy are different checks.',
        '双方公开第 3、7 轮的比特作抽检，结果 0/2 不一致；这两位公开过就不能再用。第 1、4 轮的 01 只作为候选密钥材料。例子故意很小，不能据此宣称安全。实际协议随机选抽样轮次，用有限样本给泄漏定界，界限不达标就中止；若通过，再做纠错与保密放大，输出更短的密钥。“两边一致”与“旁人不知道”是两项不同的检查。'),
        t('Basis choices and error-correction messages need an authenticated classical channel. BB84 does not authenticate an unknown peer by itself, and an ideal circuit does not model transmission loss, photon sources or detectors.',
          '比较基和纠错消息需要经过认证的经典信道。BB84 本身不能认证陌生对端，理想电路也无法代表实际链路损耗、光源和探测器。'))
    body+=f'<p class="algorithm-references"><a href="https://arxiv.org/abs/2003.06557" target="_blank" rel="noopener noreferrer">{t("Bennett &amp; Brassard · original BB84 paper ↗","Bennett 与 Brassard · BB84 原始论文 ↗")}</a></p>'
    return block('bb84-bases',t('BB84 by hand: prepare, sift, test, then distill','手算 BB84：制备、筛选、抽检，再提炼密钥'),body)


def lattice_ring(lang):
    t=translator(lang)
    body=p(t(
        'The word “module” in ML-KEM does not mean a software module. A module is like a vector space with ring elements as coordinates and scalars; unlike a field, a ring need not let you divide by every nonzero element. First learn how a single polynomial wraps, then read matrix multiplication with polynomials instead of integers.',
        'ML-KEM 的“模”不是软件模块。它像一个向量空间，但坐标和标量来自环，而环不像域那样保证每个非零元素都可以除。先看一个多项式怎样折回，再把普通矩阵里的每个整数换成多项式。'))
    body+=math('Toy: R = F₅[x]/(x²+1)\nx² ≡ −1 ≡ 4\nA=1+x, s=x, e=1 → As+e=(1+x)x+1 ≡ x')
    body+=p(t(
        'This toy example reduces coefficients mod 5 and reduces powers of x using x²=−1. Both rules are needed; coefficient reduction alone leaves the wrong degree. The algebraic rule used by ML-KEM is x²⁵⁶=−1 with coefficients modulo 3329, but its vectors, sampling, encoding and security parameters are completely different from this toy.',
        '这个玩具例中，系数按模 5 化简，x 的幂按 x²=−1 折回。这是两条规则；只对系数取模，多项式次数仍不对。ML-KEM 中的折回关系是 x²⁵⁶=−1，系数模 3329，但它的模向量、采样、编码和安全参数与玩具例完全不同。'))
    body+=grid(t('Three levels of structure','三类代数结构'),
        ('LWE',t('Noisy linear equations over modular scalars.','模整数上的带噪线性方程。')),
        ('Ring-LWE',t('Noisy products in a polynomial quotient ring.','多项式商环上的带噪乘积。')),
        ('Module-LWE',t('Noisy matrix–vector products over a ring.','环元素组成矩阵和向量，再做带噪乘法。')))
    body+=f'<p class="algorithm-references"><a href="pqc-algorithms{".zh" if lang=="zh" else ""}.html#mlkem-worked">{t("Next: work through the ML-KEM cancellation example ↗","下一步：手算 ML-KEM 中的抵消 ↗")}</a></p>'
    return block('lattice-ring',t('From modular scalars to polynomial vectors','从模整数到多项式向量'),body)


def contracts(lang):
    t=translator(lang)
    body=p(t(
        'When a standard says “secure,” ask what the attacker can do, what the challenger returns, and what counts as winning. For a KEM, the test is about the encapsulated shared secret, not arbitrary plaintext encryption. For a signature, the test is about creating a new valid signed object, not keeping the message secret.',
        '看到规范说“安全”，先问：对手能做什么、挑战者返回什么、怎样才算赢？对 KEM，考的是封装共享秘密能否被区分，不是随意加密业务明文。对签名，考的是能否构造新的有效签名对象，不是消息能否保密。'))
    body+=table([t('Goal','概念'),t('Attacker’s task','对手要完成的任务'),t('What this goal does not give you','它并不等于')],[
        ['IND-CPA',t('Distinguish a real encapsulated secret from a random string, without access to a decapsulation oracle. Anyone with the public key can encapsulate.','区分真正的封装秘密与等长随机值，但不能请求解封。有公钥就能自行封装。'),t('Robustness against chosen ciphertexts.','抵御选择密文。')],
        ['IND-CCA',t('Same test, now with access to a decapsulation oracle, except for the challenge ciphertext.','还是区分真实秘密和随机值，但允许请求解封其他密文，挑战密文除外。'),t('Peer authentication, safe error handling in every implementation, or an automatically secure hybrid.','对端认证、任何实现都不会泄漏，或随意组合就安全。')],
        ['EUF-CMA',t('After obtaining signatures on chosen messages, produce a valid signature for a new message.','在能请求对自选消息签名的条件下，为一个未签过的消息造出有效签名。'),t('Confidentiality or replay prevention.','消息保密性或防重放。')],
        ['SUF-CMA',t('Produce a new valid message/signature pair not returned by the signing oracle, even for a previously signed message.','造出签名接口未给过的新有效“消息／签名”对，即使消息本身已经签过。'),t('A general claim about every signature scheme or its protocol.','所有签名算法或使用它们的协议都自动满足。')],
    ])
    body+=p(t(
        'Keep three levels apart: the assumption (such as Module-LWE), the primitive and its security game (such as an IND-CCA KEM), and the full protocol (TLS authentication, negotiation and transcript binding). Then audit the actual implementation separately: randomness, key handling, constant-time behavior, and failure paths.',
        '区分三个层次：底层假设（例如 Module-LWE）、原语及其安全游戏（例如满足 IND-CCA 的 KEM），以及完整协议（例如 TLS 的认证、协商和握手绑定）。最后再单独审核实际实现的随机源、密钥管理、常量时间和失败路径。'))
    return block('security-games',t('From a hard problem to a security claim','从困难问题到安全游戏'),body)


def lab_evidence(lang):
    t=translator(lang)
    guide='quantum-guide'+('.zh' if lang=='zh' else '')+'.html'
    pqc='pqc-algorithms'+('.zh' if lang=='zh' else '')+'.html'
    body=p(t(
        'For a run that needs no package downloads or cloud account, use the bundled script from the site checkout: python3 labs/bell_state.py. It reports exact ideal probabilities followed by 1,000 seeded draws. Both q₀ and q₁ get names; the bundled script writes them as |q₀q₁⟩. Do not assume that every simulator prints classical bits in the same order.',
        '如果不想先装包或登录云平台，可以在本站仓库直接运行 python3 labs/bell_state.py。它先列精确的理想概率，再用固定种子抽样 1,000 次。脚本的状态标签写成 |q₀q₁⟩；不要默认所有模拟器的经典位顺序都一样。'))
    body+=table([t('Step','检查'),t('What to record','记下什么'),t('Expected observation','预期观察')], [
        [t('Check labels','确认标签'),t('Which qubit maps to which classical bit? For a sanity check prepare only q₀=1.','哪个量子比特测到哪个经典位？先只制备 q₀=1 对照。'),t('In the bundled convention that is 10. When q₀ maps directly to bit 0 in a two-bit Qiskit classical register it is displayed as 01.','本站约定显示 10；若 q₀ 直接测到 Qiskit 两位经典寄存器的 bit 0，显示为 01。')],
        [t('Record the prediction','写下预测'),t('Exact distribution, number of shots, seed, backend.','精确分布、测量次数、种子和后端。'),t('Ideal Z-basis Bell: only 00 and 11, at ½ each. A finite run need not split evenly.','理想 Bell 的 Z 基只出现 00、11，各 ½；有限次数不一定平分。')],
        [t('Record what the toy proves','写下结论边界'),t('For PQC: separate round-trip correctness, malformed input handling and security assumptions.','对 PQC：区分正向往返正确性、畸形输入处理和安全假设。'),t('Matching secrets on test vectors show a functional path; they do not establish IND-CCA security or rule out timing leakage.','测试向量中共享秘密一致能说明功能路径正确，不能证明 IND-CCA 或排除时序泄漏。')],
    ])
    body+=f'<div class="algorithm-quicklinks"><a href="{guide}#measurement-evidence">{t("Read measurement and statistics ↗","阅读测量和统计 ↗")}</a><a href="{pqc}#security-games">{t("Read the security games ↗","阅读安全游戏 ↗")}</a></div>'
    return block('lab-evidence',t('Record the experiment so another reader can reproduce it','怎样记录实验，才能让另一个人复现？'),body)


def insert_before_close(html, anchor, marker_id, content):
    """Replace only our previous generated material under a stable section."""
    begin=f'<!-- FOUNDATION:{marker_id} -->'
    end=f'<!-- /FOUNDATION:{marker_id} -->'
    html=re.sub(re.escape(begin)+r'.*?'+re.escape(end),'',html,flags=re.S)
    at=html.index('</section>',html.index(f'id="{anchor}"'))
    return html[:at]+begin+content+end+html[at:]


def add_styles(html):
    path=Path(__file__).with_name('foundations.css')
    token=sha256(path.read_bytes()).hexdigest()[:12]
    html=re.sub(r'<link rel="stylesheet" href="foundations\.css\?v=[0-9a-f]+">','',html)
    return html.replace('</head>',f'<link rel="stylesheet" href="foundations.css?v={token}"></head>')
