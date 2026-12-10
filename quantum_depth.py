"""Bilingual additions: gate circuits, hardware evidence, Shor and Grover."""
from html import escape
from learning_diagrams import figure, flow
from discussion_figures import original_gallery

def helpers(lang):
    # Deferred import keeps the extension independent of the build entry point.
    from learning_content import translator, p, math, table
    return translator(lang), p, math, table

def heading(label, ident=None):
    return f'<h3 id="{ident}">{label}</h3>' if ident else f'<h3>{label}</h3>'

def link(label, url):
    return f'<a href="{url}">{escape(label)}</a>'

def visual(lang, ident, title, nodes, caption):
    return figure(lang, ident, title, flow([(escape(a),escape(b),c) for a,b,c in nodes]),escape(caption))

def original_figure(lang, ident, title, caption, *assets):
    return figure(lang,ident,title,original_gallery(lang,*assets),escape(caption),discussion=True)

def gate_figure(lang):
    t,*_=helpers(lang)
    return original_figure(lang,'depth-gates',t('Read the gate diagrams from the discussion','按对话原图读量子门'),
      t('Z changes relative phase, CNOT acts conditionally, and the H + CNOT circuit prepares a Bell pair.',
        'Z 改变相对相位，CNOT 是受控门，H + CNOT 线路制备 Bell 对。'),
      ('gate-z-phase',t('Z: same probabilities, different relative phase','Z 门：概率相同，相对相位不同'),
       t('The two amplitudes start positive; Z flips the |1⟩ amplitude but leaves computational-basis probabilities unchanged.',
         '两个振幅起初为正；Z 将 |1⟩ 的振幅变号，但不改变计算基测量概率。')),
      ('gate-cnot',t('CNOT: separate control and target','CNOT：分清控制位与目标位'),
       t('The first wire carries a unchanged; the second carries a XOR b.','第一条线的 a 不变，第二条线得到 a 异或 b。')),
      ('gate-bell',t('Bell pair circuit','Bell 对线路'),
       t('H first creates a superposition on the top wire; CNOT correlates it with the bottom wire.',
         'H 先让上方比特进入叠加，CNOT 再使上下两条线产生关联。')),
      ('bloch-sphere',t('Bloch sphere: a pure qubit','Bloch 球：纯态量子比特'),
       t('θ and φ express the amplitude ratio and relative phase; an overall phase is not shown.',
         'θ 与 φ 表达振幅比例及相对相位；整体相位不体现在球面上。')))

def gates(lang):
    t,p,m,table=helpers(lang)
    return '<div class="depth-block" id="gates">'+heading(t('Quantum gates and circuits: follow the state along the wires','量子门电路：沿着线追踪状态'))+p(t(
        'A pure qubit is |ψ⟩ = α|0⟩ + β|1⟩. A ket is a column vector; its entries are complex amplitudes, not probabilities. Measuring in the computational basis yields 0 or 1 with probabilities |α|² and |β|². A shared global phase is unobservable, but a relative phase can change a later measurement.',
        '纯态量子比特写成 |ψ⟩ = α|0⟩ + β|1⟩。Ket（右矢）是列向量；元素是复数振幅，不是概率。在计算基上测量，0 和 1 的概率分别是 |α|²、|β|²。整体相位不可观测，但分量之间的相对相位能改变之后的测量结果。'),
        t('A closed-system gate acts as a unitary matrix U: it preserves the norm and is undone by U†. Wires are registers, not copies of a qubit. Gates in sequence multiply the state in time order (the rightmost matrix acts first); gates on separate wires combine by tensor product. Measurement is not another unitary gate on the measured qubit.',
          '封闭系统中的量子门是酉矩阵 U：保持归一化，用 U† 可以逆转。线路是寄存器，不代表复制量子态。沿时间依次作用的门用矩阵复合（最右侧矩阵先作用），独立线路上的门用张量积合成。测量不是对被测比特施加另一个酉门。'))+gate_figure(lang)+m('H = (1/√2) [[1, 1], [1, −1]]\nH|0⟩ = |+⟩,  Z|+⟩ = |−⟩,  H|−⟩ = |1⟩\nCNOT |a,b⟩ = |a, a ⊕ b⟩   (q₀ is the control)')+table(
        [t('Gate','门'),t('Action','作用'),t('How to recognize it','阅读要点')],
        [['X / Z',t('X swaps basis labels; Z flips the phase of |1⟩','X 交换基态，Z 翻转 |1⟩ 的相位'),t('Z alone does not change Z-basis probabilities','只有 Z 门时，计算基概率不变')],
         ['H',t('Exchanges X and Z bases; H² = I','转换 X 基和 Z 基；H² = I'),t('H twice undoes the first H, not a second random flip','连续两个 H 还原状态，并非两次随机抛硬币')],
         ['S / T','diag(1, i) / diag(1, e^(iπ/4))',t('Relative-phase gates; T is non-Clifford','相位门；T 是非 Clifford 门')],
         ['CNOT / CZ',t('Controlled bit flip / controlled sign','受控翻转 / 受控相位反转'),t('A controlled gate can entangle suitable inputs','合适输入下，受控门可以制造纠缠')],
         ['CCNOT',t('Toffoli: flip the target if both controls are 1','Toffoli：两个控制位同为 1 才翻转目标'),t('A building block for reversible arithmetic','可逆算术的构件')]])+p(t('Example: H alone makes a 50/50 distribution; HZH gives 1 with certainty. A classical random-bit mixture would not produce the same interference. On hardware, compilers map these abstract gates to the backend’s native gates and connectivity, so a compact diagram need not be a shallow physical circuit.',
        '例如，单做 H 后是 50/50；执行 HZH 则一定得到 1。经典随机比特的混合态不能产生同样的干涉。硬件上还要把抽象门编译成后端原生门并满足连通性，因此图看起来短，不代表物理线路就浅。'))+'</div>'

def hardware(lang):
    t,p,m,table=helpers(lang)
    evidence=[
        (link(t('Willow surface-code experiment','Willow 表面码实验'),'https://arxiv.org/abs/2408.13687'),t('Measured · below-threshold logical memory','实测 · 低于阈值的逻辑存储'),t('Larger code distances suppressed logical errors in that experiment. This does not measure a long universal circuit.','该实验中，增大码距降低了逻辑错误；并未据此测量长程通用线路。')),
        (link('Quantinuum Helios · 2026','https://arxiv.org/abs/2610.24077'),t('Preprint reporting measured color-code memory and Clifford benchmarking','预印本报告色码存储与 Clifford 基准实测'),t('For distance 7, about 5 × 10⁻⁶ logical memory error per round in the reported setup. Memory rounds and arbitrary logical gates are different units.','该实验的距离 7 逻辑存储每轮错误率约 5 × 10⁻⁶。存储轮次与任意逻辑门不是同一个单位。')),
        (link(t('Neutral-atom architecture','中性原子架构'),'https://pubmed.ncbi.nlm.nih.gov/41214350/'),t('Measured · up to 448 atoms, multiple QEC components','实测 · 最多 448 个原子，验证多项纠错组件'),t('Below-threshold surface-code characterization and logical operations demonstrate building blocks, not a cryptanalytic run.','低于阈值的表面码表征及逻辑操作验证了组成技术，不是密码分析运行。')),
        (link(t('Willow contextuality · Nov 2026','Willow 情境性实验 · 2026 年 11 月'),'https://research.google/blog/a-game-you-cannot-win-unless-you-have-a-quantum-computer/'),t('Measured · bounded-resource benchmark','实测 · 限定资源的基准任务'),t('A quantum–classical separation for specified tasks and constraints is not an end-to-end speedup for arbitrary applications.','特定任务和限制下的量子—经典差异，不等于任意应用都有端到端加速。')),
        (link(t('IBM Starling update · Nov 2026','IBM Starling 更新 · 2026 年 11 月'),'https://www.ibm.com/quantum/blog/path-to-ibm-quantum-starling'),t('Roadmap · hardware component validation','路线图 · 部件验证'),t('Nonlocal coupler validation is different from delivering the planned fault-tolerant system. The manufacturer article is optional.','非局部耦合器验证不等于计划中的容错整机已交付。厂商文章为选读。')),
        (link('RSA-2048 · Gidney 2025','https://arxiv.org/abs/2505.15917'),t('Resource estimate · not a run','资源估算 · 非实测'),t('Under one million noisy physical qubits and under a week in the paper’s assumed architecture and error model.','在论文假定的架构与噪声模型下，估算少于百万有噪物理比特、一周以内。')),
        (link('RSA-2048 · Nov 2026', 'https://arxiv.org/abs/2611.08907'),t('Updated circuit estimate · not a run','更新的电路估算 · 非实测'),t('A preprint reports fewer Toffoli gates under matched accounting at fixed logical widths; it does not measure physical hardware or wall-clock runtime.','预印本在匹配的计数口径、固定逻辑宽度下报告更少的 Toffoli 门；不是物理硬件或实际耗时实测。')),
        (link('ECDLP · 2026','https://arxiv.org/abs/2607.13816'),t('Circuit estimate · not a run','电路估算 · 非实测'),t('835 logical qubits for the studied 256-bit prime-field curve construction; not a physical device requirement or an attack date.','所研究的 256 位素域曲线构造估算为 835 个逻辑比特，不是整机物理比特需求，也不是攻击日期。')),
    ]
    return '<section class="guide-section algorithm-section" id="hardware"><div class="guide-heading"><span>STATUS / 2026-12-10</span><h2>'+t('How close is hardware to running these algorithms?','硬件距离运行这些算法还有多远？')+'</h2></div>'+p(t(
        'Physical qubits are hardware degrees of freedom. A logical qubit is encoded across physical resources, with syndrome extraction and a decoder tracking errors without reading the encoded data. For a given code and noise regime, below threshold means error suppression improves as code distance grows.',
        '物理量子比特是硬件自由度。逻辑量子比特编码在多个物理资源中，靠提取错误征兆和解码来跟踪错误，而不读出被编码的数据。在给定码与噪声条件下，“低于阈值”意味着增大码距可以更有效地压低逻辑错误。'))+visual(lang,'depth-qec',t('Three layers, three kinds of numbers','三层能力，三类数字'),[
        (t('Physical device','物理器件'),t('Count, connectivity, gate error and cycle time','数量、连通性、门错误率和周期时间'),''),
        (t('Encoded operation','编码操作'),t('Code distance, syndrome rounds, logical error and decoder throughput','码距、征兆轮数、逻辑错误率和解码吞吐'),'accent'),
        (t('Algorithm budget','算法预算'),t('Logical width, gate count and depth, non-Clifford resources and total runtime','逻辑比特宽度、门数、深度、非 Clifford 资源和总时间'),'caution')],
        t('A chip count, a logical memory benchmark and an algorithm resource estimate are not comparable scores.','芯片比特数、逻辑存储测试和算法资源估算不能放在同一排行榜里比较。'))+table(
        [t('Evidence','证据'),t('Type','类型'),t('What it establishes','可以得出的结论')],evidence)+p(t(
        'As of 10 December 2026, the cited results do not demonstrate cryptographically relevant factoring of RSA-2048 or recovery of a production-size ECC key on quantum hardware. Efficient logical memory has to be paired with logical gates, routing, sustained decoding and non-Clifford throughput. As a rough union bound, L operations each with failure probability ≤ p have failure probability ≤ Lp; a single benchmark p is not a substitute for the whole workload.',
        '截至 2026 年 12 月 10 日，以上成果不代表已用量子硬件分解 RSA-2048 或求回生产规模 ECC 私钥。低错误率逻辑存储还要配合逻辑门、路由、持续解码和非 Clifford 运算吞吐。粗略联合界：若 L 次操作各自失败概率 ≤ p，总失败概率 ≤ Lp；不能把某个基准测试的 p 当成整条线路的统一错误率。'))+'</section>'

def shor_depth(lang):
    t,p,m,table=helpers(lang)
    labels=['1','2','4','8']*2
    state='<div class="depth-period" role="img" aria-label="'+t('Repeating residues 1, 2, 4, 8','余数 1、2、4、8 周期重复')+'">'
    state+=''.join(f'<div class="residue r{i%4}"><small>x={i}</small><b>{r}</b></div>' for i,r in enumerate(labels))+'</div>'
    spectrum='<div class="depth-spectrum" role="img" aria-label="'+t('Q equals 32; four equally high peaks at 0, 8, 16, 24','Q 等于 32；0、8、16、24 四个等高峰')+'">'
    spectrum+=''.join(f'<div><span></span><b>{k}</b><small>¼</small></div>' for k in (0,8,16,24))+'</div>'
    note=t('The periodic comb becomes regularly spaced peaks, not a readout of all modular powers. The diagram uses an exact-divisor teaching case.','等间距的梳状序列变为等间距峰，不是一次读出所有模幂。图中选用周期整除寄存器长度的教学例子。')
    calc=figure(lang,'depth-fourier',t('From residue pattern to Fourier peaks','从模幂余数序列到傅里叶峰'),
        original_gallery(lang,('fourier-time-frequency',t('From time to frequency','从时域看频域'),
            t('The original schematic shows a change of basis. In the QFT example below the plotted spikes are probabilities of outcomes, not a full classical readout of amplitudes.',
              '对话原图示意基的转换。下面 QFT 算例的峰对应测量概率，不表示能把量子振幅完整读出来。')))+
        '<p class="depth-figure-note">'+t('Site calculation · Q=32:','本站算例 · Q=32：')+'</p>'+state+spectrum,note)
    ecc=original_figure(lang,'depth-ecd-grid',t('RSA factoring and ECC discrete logarithms','RSA 因子分解与 ECC 离散对数'),
      t('The original diagrams show the classical factor step and the shared Fourier idea. They do not say RSA and ECC have the same resource cost.',
        '原图分别给出经典求因子步骤和共同的傅里叶思路，不意味着 RSA 与 ECC 的运算资源相同。'),
      ('shor-factor-15',t('N = 15: from order to factors','N = 15：从阶到因子'),
       t('With a=2 and order 4, factoring 2⁴−1 gives candidates 3 and 5; both are checked against N.',
         '底数 a=2、阶为 4，分解 2⁴−1 得到 3 与 5，再用 gcd 对 N 检查。')),
      ('shor-rsa-ecc',t('Same Fourier idea, different problems','共同傅里叶思路，不同难题'),
       t('RSA uses a one-dimensional order, while ECDLP uses a hidden relation in two registers.',
         'RSA 一侧求一维周期，ECDLP 一侧从双寄存器中采样隐藏关系。')))
    return '<div class="depth-block">'+heading(t('What the Fourier transform sees','傅里叶变换究竟“看见”什么'),'shor-fourier')+p(t(
      'A classical loop can find r by enumerating modular powers until 1 returns. The difference is scaling: a scan can take r steps, while Shor uses polynomial-size reversible arithmetic, interference and classical reconstruction. This comparison is with order scanning, not a claim that the best classical factoring algorithm is trial division.',
      '普通计算机也可以逐项算模幂，等 1 再出现就找到 r。差别在规模：逐项扫描可能要 r 步，而 Shor 用多项式规模的可逆运算、干涉和经典重建。这是在区别求阶方法，不是在说最好的经典分解算法是试除法。'))+calc+p(t(
      'To see the interference, condition on measuring 1 in the work register of the N=15 example. Here use a shorter Q=32 register than the Q=256 interactive example: the first register has equal amplitude at x=0,4,…,28. Work-register measurement is optional; conditioning is a way to explain the observed peaks.',
      '以 N=15 为例，假设工作寄存器测得 1。这里使用比互动例子的 Q=256 更短的 Q=32：第一寄存器只在 x=0、4、…、28 处有等振幅。测量工作寄存器不是必要步骤，这里只是借助条件化解释峰从哪里来。'))+m('A(k) = (1/√(32·8)) Σ(j=0…7) exp(−2πik·4j/32)\n k ≡ 0 (mod 8): all 8 phases align → |A(k)|² = 1/4\n otherwise: the phases cancel → |A(k)|² = 0')+p(t(
      'In generic cases r does not divide Q, so samples cluster near k/Q ≈ j/r, not at exact grid points. Continued fractions recover candidates; an individual denominator can be only a divisor of r if the fraction reduces. Repeated samples and modular checks are needed. The QFT does not expose its amplitude vector to the reader.',
      '一般情况下 r 不整除 Q，样本出现在 k/Q ≈ j/r 附近而不是恰好落点。用连分数恢复候选；分数约分后，单次得到的分母可能只是 r 的约数，需要重复采样并做模运算校验。QFT 也不会把振幅向量完整读出来。'))+heading(t('RSA versus ECC: one-dimensional period versus two-dimensional relation','RSA 与 ECC：一维周期与二维关系'),'shor-rsa-ecc')+p(t(
      'RSA: the period of x ↦ aˣ mod N gives the order r. After factoring N=pq, the public exponent e can be inverted modulo lcm(p−1,q−1) to obtain a matching private exponent. This is why factoring compromises both RSA-based encryption and signatures.',
      'RSA：x ↦ aˣ mod N 的周期给出阶 r。分解 N=pq 后，可把公开指数 e 对 lcm(p−1,q−1) 求逆，得到匹配的私钥指数。这就是分解同时威胁 RSA 加密和签名的原因。'),
      t('ECC: given P and Q=dP in a prime-order subgroup of order n, consider f(a,b)=aP+bQ=(a+db)P. All shifts (−dt,t) leave f unchanged. A two-register Fourier sample is orthogonal to those shifts, giving v≡du mod n with the sign convention in the diagram. When u ≠ 0, d ≡ v·u⁻¹ mod n; verify dP=Q. This solves the discrete logarithm, not factorization.',
        'ECC：给定素数阶 n 子群中的 P 和 Q=dP，考察 f(a,b)=aP+bQ=(a+db)P。所有位移 (−dt,t) 都不改变 f。双寄存器傅里叶采样与这些位移正交，按这里的符号约定得到 v≡du mod n。若 u≠0，则 d≡v·u⁻¹ mod n，最后核对 dP=Q。这个问题是离散对数，不是分解。'))+ecc+m('Toy group: n=5, d=2\nShift (−2,1): a+2b stays unchanged\nFourier sample (u,v)=(3,1):  −2·3+1 ≡ 0 (mod 5)\n1·3⁻¹ ≡ 2 (mod 5)')+p(t(
      'Real circuits implement reversible modular multiplication or reversible point operations, not hand-filled tables. An RSA estimate therefore cannot be transferred to ECDLP just by changing the bit length. ECDH and ECDSA both rely on hiding the scalar, even though their protocol roles differ.',
      '真实线路需要可逆模乘或可逆点运算，不是把这张手算表装进量子机。RSA 的资源估算不能只换个位数就用到 ECDLP。ECDH 与 ECDSA 的协议用途不同，但都依赖标量难以求回。'))+'</div>'

def grover_depth(lang):
    t,p,m,table=helpers(lang)
    return '<div class="depth-block">'+heading(t('What an oracle actually costs','Oracle 到底要做什么'),'grover-aes-hash')+p(t(
      'The oracle is a reversible implementation of a yes/no predicate, not a database containing the key. Compute a predicate into a work register, apply a conditional phase, then uncompute the workspace. Otherwise leftover garbage stays entangled with the candidate register and the ideal diffusion step need not behave as claimed.',
      'Oracle 是“是否匹配”判定的可逆实现，不是装着正确密钥的数据库。先把判定算进工作寄存器，按结果翻转相位，再反算清理工作区；否则残留信息与候选寄存器纠缠，理想的扩散步骤就不一定按预期工作。'))+original_figure(lang,'depth-oracle',t('Phase marking and diffusion in the original diagrams','原图：相位标记与扩散'),
      t('The Oracle figure shows the logical predicate. A reversible implementation also uncomputes temporary state. The rotation view applies to one marked item among eight.',
        'Oracle 原图画的是逻辑判定；真正的可逆线路还要反算清理工作区。右图以八个候选中只有一个匹配为例。'),
      ('grover-aes-oracle',t('AES candidate check','AES 候选检验'),
       t('Compare the computed ciphertext with the known ciphertext; only a match acquires a negative sign.',
         '把候选密钥算出的密文与已知密文比较；只给匹配项的振幅加负号。')),
      ('grover-amplitude-rotation',t('Two reflections rotate the state','两次反射使状态旋转'),
       t('A phase flip followed by diffusion moves the state toward the marked direction. Measurement probabilities use squared amplitudes.',
         '相位翻转及扩散使状态朝标记方向转动；测量概率由振幅模方给出。')))+m('aᵢ after diffusion = 2·mean(a) − aᵢ\nθ = arcsin(√(M/N));   P(success after j rounds) = sin²((2j+1)θ)')+p(t(
      'If one of eight candidates is marked, the first round raises success from 1/8 to 25/32, not 100%. More rounds can overshoot. For M marked items, the ideal query cost is O(√(N/M)); the candidate must still be checked after measurement.',
      '若八个候选只有一个被标记，一轮把成功率从 1/8 提升到 25/32，并非必然成功。迭代过多会越过峰值。M 个候选匹配时，理想查询次数为 O(√(N/M))；测量后仍需验证。'))+table(
      [t('Target','目标'),t('Predicate or problem','判定或问题'),t('Idealized query scaling','理想查询量级')],
      [[t('AES key search','AES 密钥搜索'),t('Key matches known plaintext/ciphertext pairs; enough pairs are needed to filter accidental matches. AES-256 does not have a uniquely identified key from one 128-bit pair.','候选密钥符合已知明密文对；需有足够的独立约束来过滤偶然匹配。一个 128 位明密文对不能唯一确定 AES-256 密钥。'),t('With one matching key: about 2⁶⁴ / 2¹²⁸ for AES-128 / AES-256 (exponents only).','假设唯一匹配密钥：AES-128 / AES-256 约 2⁶⁴ / 2¹²⁸（只比较指数）。')],
       [t('Hash preimage','哈希原像'),t('For a fixed target digest y, find x with H(x)=y under an ideal-hash and suitable search-domain model.','给定目标摘要 y，找 H(x)=y 的 x；假设理想哈希且候选域合适。'),t('For an n-bit output, O(2ⁿ⁄²); SHA-256 has an ideal preimage query scale of 2¹²⁸.','n 位输出为 O(2ⁿ⁄²)；SHA-256 的理想原像查询量级是 2¹²⁸。')],
       [t('Hash collision','哈希碰撞'),t('Find any distinct x,y with the same output; no target digest is fixed.','找任意两个摘要相同的不同输入，并未指定目标摘要。'),t('Different problem: BHT gives O(2ⁿ⁄³) in the ideal model with substantial storage and coherent lookup; classical birthday scale is O(2ⁿ⁄²).','不同问题：BHT 在理想模型、使用大量存储和相干查找时为 O(2ⁿ⁄³)；经典生日界量级为 O(2ⁿ⁄²)。')]])+p(t(
      'Query counts are not seconds, and “128 bits of ideal query complexity” is not a complete security assessment. Each query includes reversible arithmetic and uncomputation; circuit depth, fault-tolerant gates, memory, parallelization and verification determine concrete cost. Grover does not supply Shor’s polynomial-time shortcut for AES or hashes.',
      '查询量不是秒数，“128 位理想查询复杂度”也不是完整安全评估。每次查询包含可逆计算及反算；线路深度、容错门、内存、并行化与验证决定实际成本。Grover 没有给 AES 或哈希带来像 Shor 那样的多项式捷径。'))+'<p class="algorithm-references">'+link(t('Reversible AES resource analysis','可逆 AES 资源分析'),'https://arxiv.org/abs/1512.04965')+' · '+link(t('BHT collision algorithm','BHT 碰撞算法'),'https://arxiv.org/abs/quant-ph/9705002')+'</p></div>'
