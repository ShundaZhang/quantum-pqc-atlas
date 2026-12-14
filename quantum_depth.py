"""Example-first bilingual lessons for quantum gates, Shor and Grover."""
from html import escape
from learning_diagrams import figure, flow, diagram
from discussion_figures import original_gallery
from lesson_figure import figures

def helpers(lang):
    from learning_content import translator, p, math, table
    return translator(lang), p, math, table

def heading(label, ident=None):
    return f'<h3 id="{ident}">{label}</h3>' if ident else f'<h3>{label}</h3>'

def link(label, url):
    return f'<a href="{url}">{escape(label)}</a>'

def visual(lang, ident, title, nodes, caption):
    return figure(lang, ident, title, flow([(escape(a),escape(b),c) for a,b,c in nodes]),escape(caption))

def original_figure(lang, ident, title, caption, *assets):
    return figure(lang,ident,title,original_gallery(lang,*assets),escape(caption))

def disclosure(label, body):
    return f'<details class="lesson-more"><summary>{escape(label)}</summary>{body}</details>'

def gates(lang):
    t,p,m,table=helpers(lang)
    gallery=original_figure(lang,'depth-gates',t('What changes at each gate?','沿着线路看：每个门改变了什么？'),
        t('Read the wires left to right. A wire carries the state; it does not copy it.','线路从左往右读。线传递状态，不复制状态。'),
        ('gate-z-phase',t('Z flips a sign, not a probability','Z 翻转符号，概率不变'),
         t('Both outcomes still have probability ½. The minus sign matters when another gate combines the amplitudes.','两个结果仍各有 ½ 概率；后续的门把振幅相加时，负号才显出作用。')),
        ('gate-cnot',t('CNOT: the upper bit controls the lower one','CNOT：上面的位控制下面的位'),
         t('The first wire carries a unchanged; the second carries a XOR b.','第一条线的 a 不变；第二条线输出 a XOR b。')),
        ('gate-bell',t('H then CNOT makes a Bell pair','先 H 再 CNOT，制备 Bell 对'),
         t('Starting at 00, H gives the 00 and 10 terms. CNOT changes 10 to 11, leaving 00 unchanged.','从 00 出发，H 得到 00 和 10 两项。CNOT 只把 10 变成 11。')),
        ('bloch-sphere',t('Bloch sphere: one pure qubit','Bloch 球：单个纯态量子比特'),
         t('θ sets the amplitude ratio; φ is the relative phase. This is not a picture of a particle moving in space.','θ 决定振幅比，φ 表示相对相位。这不是粒子在空间中移动的轨迹。')))
    path=visual(lang,'depth-gate-path',t('The H–Z–H experiment','做一遍 H–Z–H'),
        [('|0⟩',t('Start with 0','从确定的 0 开始'),''),
         ('H → |+⟩',t('Equal amplitudes, both positive','两个振幅相等且为正'),'accent'),
         ('Z → |−⟩',t('Same probabilities, opposite signs','概率不变，振幅符号相反'),'caution'),
         ('H → |1⟩',t('The 0 contributions cancel; 1 is certain','通往 0 的两项抵消，结果一定是 1'),'accent')],
        t('Compare H → H, which returns 0. If you measure in the middle, you no longer have the same interference experiment.',
          '对照 H → H：它会回到 0。如果在中途测量，就不再是同一个干涉实验。'))
    return '<div class="depth-block" id="gates">'+heading(t('Read a qubit as amplitudes, not a hidden bit','先读懂一个量子比特：它不是藏起来的 0 或 1'))+p(t(
        '|ψ⟩ is a ket in Dirac notation: a column of amplitudes. In α|0⟩ + β|1⟩, |α|² and |β|² are the probabilities of reading 0 and 1. The amplitudes can have signs or complex phases. A quantum gate changes the amplitudes, not just the probabilities.',
        '|ψ⟩ 是狄拉克记号里的右矢，可以看成一列振幅。在 α|0⟩ + β|1⟩ 中，读到 0 和 1 的概率分别是 |α|² 和 |β|²。振幅可以有正负，也可以有复相位。量子门改变的是振幅，不只是概率。'))+path+gallery+disclosure(t('Reference: matrices, bras and common gates','展开：矩阵、左矢与常见门'),
        m('H = (1/√2) [[1, 1], [1, −1]]\nH|0⟩ = |+⟩,  Z|+⟩ = |−⟩,  H|−⟩ = |1⟩\nCNOT |a,b⟩ = |a, a ⊕ b⟩')+p(t(
        'A bra ⟨ψ| is the conjugate transpose of the ket. ⟨φ|ψ⟩ is a scalar overlap; |ψ⟩⟨φ| is an operator. A gate on a closed register is unitary: U† reverses U. In a product of matrices the rightmost acts first. Gates on independent wires combine by tensor product. Measurement is not another unitary gate on that register.',
        '左矢 ⟨ψ| 是右矢的共轭转置；内积 ⟨φ|ψ⟩ 是一个数，外积 |ψ⟩⟨φ| 是一个算符。封闭寄存器上的门是酉变换：U† 可以还原 U。矩阵连乘从最右开始作用；独立线路上的门通过张量积组合。测量不是同一寄存器上的另一个酉门。'))+
        figures(lang,('controls-cz',
          t('CZ changes a phase without flipping a bit','CZ 不翻比特，只改相位'),
          t('CZ is diagonal with entries (1,1,1,−1) in the computational basis. It multiplies the |11⟩ amplitude by −1. The two dots are symmetric: either wire can be called the control.',
            '在计算基中，CZ 的对角项是 (1,1,1,−1)，只把 |11⟩ 的振幅乘 −1。两个实心点是对称的，叫哪根线“控制端”都可以。')))+
        table([t('Gate','门'),t('Read it as','可以这样记')],[
            ['X / Y / Z',t('X flips the bit; Z flips the relative sign; Y changes the bit and phases','X 翻位；Z 翻相对符号；Y 翻位并改变相位')],
            ['H',t('Mixes the two amplitudes; H twice is identity','把两个振幅加减混合；执行两次回到原态')],
            ['S / T / Rₓ,Rᵧ,R_z',t('Phase and rotation gates; T is non-Clifford','相位门和旋转门；T 不是 Clifford 门')],
            ['CNOT / CZ / Toffoli',t('Controlled bit flip, controlled phase flip, two-control bit flip','受控翻位、受控相位翻转、双控制位翻转')]]))+'</div>'

def rsa_pattern(lang):
    t,p,m,table=helpers(lang)
    vals=[pow(2,x,15) for x in range(8)]
    rail='<div class="lesson-residues" role="img" aria-label="'+t('Powers mod 15: 1, 2, 4, 8, then repeat','模 15 的幂：1、2、4、8，然后重复')+'">'
    rail+=''.join(f'<span class="res-{v}"><small>x={x}</small><b>{v}</b></span>' for x,v in enumerate(vals))+'</div>'
    return figure(lang,'depth-rsa-pattern',t('The same remainder returns every four steps','每隔四步，余数就回到原值'),rail,
        t('The first return to 1 is at x=4, so the order is r=4. A classical computer can verify any one entry quickly; finding the repeat length is the hard part at scale.',
          '第一次回到 1 是 x=4，所以阶 r=4。普通计算机很快就能算出任意一项；规模大时，难的是找出整个序列的重复间隔。'))

def ecc_grid(lang):
    t,p,m,table=helpers(lang)
    def grid(title, diagonal):
        cells=''.join('<span class="'+('lit' if diagonal(x,y) else '')+'">'+('●' if diagonal(x,y) else '·')+'</span>' for y in reversed(range(5)) for x in range(5))
        return '<div class="lesson-grid-panel"><strong>'+title+'</strong><div class="lesson-square" aria-hidden="true">'+cells+'</div></div>'
    g=grid(t('Input pairs (a,b) with a+2b≡1','输入坐标 (a,b)：a+2b≡1'),lambda x,y:(x+2*y)%5==1)+grid(
        t('Measurable pairs (u,v) with v≡2u','测量坐标 (u,v)：v≡2u'),lambda x,y:(y-2*x)%5==0)
    caption=t('In each grid the horizontal coordinate increases rightward and the vertical one upward; coordinates wrap modulo 5. A highlighted output is (u,v)=(3,1), so 1·3⁻¹ ≡ 2 mod 5.',
              '两图横坐标向右增大、纵坐标向上增大，坐标按模 5 回绕。右图的亮点之一是 (u,v)=(3,1)，所以 1·3⁻¹ ≡ 2 (mod 5)。')
    return figure(lang,'depth-ecd-grid',t('A hidden step turns into a readable slope','隐藏的步长，变成可读的斜率'),
        '<div role="img" aria-label="'+escape(t('Equal-value input pairs and their Fourier sample pairs','等值输入坐标和对应的傅里叶采样坐标'))+'" class="lesson-grid-pair">'+g+'</div>',caption)

def shor_story(lang, demo):
    t,p,m,table=helpers(lang)
    body=p(t('Shor does not try all private keys. It finds a repetition rule hidden in arithmetic. An ordinary computer then uses the rule to recover a factor or a discrete logarithm.',
             'Shor 不试遍所有私钥。它找的是数学运算里藏着的重复规律；规律一旦知道，普通计算机就能接着求因子或离散对数。'))
    body+=heading(t('1. RSA: what repeats, and what does that buy us?','1. RSA：什么在重复？找到重复有什么用？'))
    body+=p(t('Try factoring 15. Start with 1 and repeatedly multiply by 2, keeping only the remainder modulo 15. After four steps we are back at 1. That four is the number Shor is trying to learn.',
              '以分解 15 为例。从 1 开始不断乘 2，每次只留模 15 的余数。走了四步回到 1；这个 4 就是 Shor 想找的数。'))+rsa_pattern(lang)
    body+=original_figure(lang,'depth-rsa-factors',t('Turn r=4 into two factors','怎样由 r=4 得出两个因子'),
        t('If the chosen base already shares a factor with N, gcd finds it classically. Otherwise, if r is odd or aʳᐟ² ≡ ±1 mod N, this attempt does not give the useful split; try another base.',
          '若底数与 N 已有公因子，普通 gcd 就能找到。否则，阶为奇数或 aʳᐟ² ≡ ±1 (mod N) 时，这一轮得不到有用的拆分，要换底数重试。'),
        ('shor-factor-15',t('Split a square minus one','把平方减一拆成两项'),
         t('2⁴ ≡ 1, so (2²−1)(2²+1) is divisible by 15. The two gcd calculations give 3 and 5.',
           '2⁴ ≡ 1，所以 (2²−1)(2²+1) 能被 15 整除。分别做 gcd，得到 3 和 5。')))
    body+=heading(t('2. The quantum part: turn the spacing into peaks','2. 量子计算做什么？把间隔变成尖峰'),'shor-fourier')
    body+=p(t('Imagine two registers: x on the left, 2ˣ mod 15 on the right. Hadamard gates prepare many x terms, and a reversible circuit correlates each term with its remainder. If the right register reads 1, the left has only x=0,4,8,… . We use this conditional view to see the pattern; measuring the right register is not required by the algorithm.',
              '把状态分成左右两个寄存器：左边放 x，右边放 2ˣ mod 15。H 门产生多个 x 项，可逆线路把每项与它的余数关联。如果右边测到 1，左边就只剩 x=0、4、8……。用这个条件化视角便于看懂规律，算法不要求实际测右边。'))
    body+=figures(lang,('shor-interference',t('Why some Fourier outcomes disappear','为什么有些傅里叶测量结果会消失？'),
        t('The waves are an analogy for adding amplitudes, not oscillating qubits. At output bin c, adjacent surviving inputs x and x+4 differ in angle by −2πc·4/256. At c=64 they point the same way; at c=32 they have opposite signs. Only after addition do we square the result to get a probability.',
          '波形用来比喻振幅相加，不是量子比特在振动。输出位置 c 上，相邻保留的输入 x 和 x+4 贡献的相位差是 −2πc·4/256。c=64 时方向一致；c=32 时正负相反。先把振幅相加，再取模平方得到概率。')))
    bins=(0,64,128,192)
    comb='<div class="lesson-residues comb" aria-hidden="true">'+''.join(f'<span class="{"lit" if x%4==0 else ""}">{x}</span>' for x in range(16))+'</div>'
    peaks='<div class="depth-spectrum" aria-hidden="true">'+''.join(f'<div><span></span><b>{x}</b><small>¼</small></div>' for x in bins)+'</div>'
    body+=figure(lang,'depth-fourier',t('Input spacing 4 → output peak spacing 64 (Q=256)','输入间隔 4 → 输出峰间隔 64（Q=256）'),
        '<div role="img" aria-label="'+t('Input has x at multiples of 4; output peaks 0,64,128,192','输入在 4 的倍数处有振幅；输出峰为 0、64、128、192')+'"><p>'+t('Input: first 16 of the 256 positions','输入：256 个位置只画前 16 个')+'</p>'+comb+'<p>'+t('After inverse QFT: four possible results, each with probability ¼','逆 QFT 后：四种测量结果，各有 ¼ 概率')+'</p>'+peaks+'</div>',
        t('At c=64, the phase advance between neighboring surviving x terms is a whole turn. The terms add. At c=32, they alternate signs and cancel. We sample one peak, not all amplitudes.',
          '测量位置 c=64 时，相邻保留项的相位正好差一整圈，方向一致，振幅相加。c=32 时，相邻项正负交替，结果抵消。测量得到的是一个峰的位置，不是整张振幅表。'))
    body+=p(t('Here c=64 gives c/Q=64/256=1/4, revealing r=4. But 128/256 reduces to 1/2, which only suggests a divisor of r; 0 tells us no order. Real cases often have peaks near, not exactly on, a grid point. Continued fractions propose denominators, and modular arithmetic and repeated samples confirm them.',
              '本例测到 c=64，c/Q=64/256=1/4，于是看到阶 4。但 128/256 约分后为 1/2，只提示阶的一个因子；测到 0 则没有阶信息。实际峰往往只接近格点：先用连分数给出候选分母，再靠模运算和多次采样核对。'))+demo
    body+=disclosure(t('Why not just use a classical FFT?', '展开：为什么经典 FFT 不能直接替代？'),
        original_gallery(lang,('fourier-time-frequency',t('From input positions to frequency components','从位置序列到频率分量'),
        t('A Fourier transform exposes a frequency pattern; quantum measurement reads only a sample.','傅里叶变换把周期换成频率信息；量子测量只能取样。')))+p(t(
        'A classical machine can evaluate one modular power with repeated squaring or scan until the repeat occurs. FFT is fast in the length of its input array, but an explicit array with Q entries can be exponentially long in the bit length of N. A quantum circuit represents the state with log₂Q counting qubits plus workspace, computes modular powers coherently, and uses inverse QFT to make spacing observable without materializing or reading out the array. This is a comparison with explicit scanning and FFT, not with the best classical factoring algorithms.',
        '普通计算机可以用快速幂求任意一项，也可以逐项找到循环。FFT 相对输入数组的长度很快，但显式构造 Q 项的数组，长度可能随 N 的位数指数增长。量子线路用 log₂Q 个计数位加工作位表示状态，相干地算模幂，再通过逆 QFT 把间隔变成可测量现象，不用生成或读出整张数组。这是在对比显式扫描和 FFT，不是在说最好的经典分解算法只能逐项试。'))+
        m('Q=256, x=4j: A(c) = (1/√(256·64)) Σ(j=0…63) exp(−2πic·4j/256)\n c ≡ 0 (mod 64): |A(c)|²=¼; otherwise: 0')+diagram(lang,'shor-circuit'))
    body+=heading(t('3. ECC: which step leaves a point unchanged?','3. ECC：沿哪个方向走，结果点不变？'),'shor-rsa-ecc')
    body+=p(t('An ECC private key is a scalar d; its public point is Q=[d]G. Modular exponentiation is not involved here. We can compute the point F(a,b)=[a]G+[b]Q. Advancing b by 1 adds Q. To keep the point unchanged, reduce a by d: that subtracts exactly the same point. The hidden step is (−d,1).',
              'ECC 私钥是整数 d，公钥是点 Q=[d]G。这里不做模幂。构造 F(a,b)=[a]G+[b]Q：b 加 1，就多加了一个 Q；要让结果点不变，把 a 减去 d，正好减掉同一个点。隐藏的步长就是 (−d,1)。'))
    body+=ecc_grid(lang)+p(t('In the toy group of order 5 with d=2, (1,0) and (4,1) give the same point. The two-register inverse Fourier transform gives samples satisfying −du+v≡0 mod n. A nonzero u in a prime-order group lets us compute d=v/u mod n and verify Q=[d]G.',
              '在阶为 5、d=2 的玩具群里，(1,0) 与 (4,1) 得到相同点。双寄存器逆傅里叶采样满足 −du+v≡0 (mod n)。若素数阶群的样本里 u≠0，就能算 d=v/u (mod n)，再检查 Q=[d]G。'))
    body+=original_figure(lang,'depth-shor-compare',t('What RSA and ECC have in common','RSA 和 ECC 共用的是什么？'),
        t('Factoring RSA exposes the information needed to invert the RSA public exponent. Solving ECC’s discrete log recovers the private scalar. The shared tool is interference and Fourier sampling, not the same arithmetic or gate budget.',
          '分解 RSA 模数后可以算出私钥指数；解 ECC 离散对数则直接得到私钥标量。两者共用的是干涉和傅里叶采样，而不是相同的运算和门预算。'),
        ('shor-rsa-ecc',t('A one-dimensional repeat and a two-dimensional relation','一维周期与二维关系'),
        t('The modular powers repeat after r steps; the point function stays unchanged under a two-coordinate shift.','模幂每隔 r 步重复；点函数沿两个坐标的组合位移保持不变。')))
    return body

def amplitude_steps(lang):
    t,p,m,table=helpers(lang)
    stages=[
        (t('1 · Prepare','1 · 准备'),(2,)*8,'12.5%'),
        (t('2 · Flip the target sign','2 · 给目标翻号'),(-2,)+(2,)*7,'12.5%'),
        (t('3 · Reflect around the mean','3 · 围绕平均值反射'),(5,)+(1,)*7,'78.125%')]
    def panel(title, vals, rate):
        bars=''.join(f'<span class="{"target" if i==0 else ""}"><i class="{"neg" if v<0 else "pos"}" style="--h:{12*abs(v)}%"></i><small>{i}</small></span>' for i,v in enumerate(vals))
        label=t('Amplitudes in units of 1/(2√8): ','振幅单位为 1/(2√8)：')+', '.join(str(v) for v in vals)
        return '<div class="amp-panel"><strong>'+title+'</strong><div class="amp-chart" role="img" aria-label="'+label+'">'+bars+'</div><small>'+t('P(target) = ','测到目标的概率 = ')+'<b>'+rate+'</b></small></div>'
    return figure(lang,'depth-grover-steps',t('Eight candidates, one match (state 0)','八个候选，只有 0 号匹配'),
        '<div class="amp-panels">'+''.join(panel(*s) for s in stages)+'</div>',
        t('Bars show signed amplitudes, not probabilities. After the sign flip, the mean is 3/(4√8). Diffusion sends a to 2·mean−a. The target amplitude becomes 2.5/√8; squaring gives 25/32.',
          '柱子画的是带符号的振幅，不是概率。翻号后平均振幅为 3/(4√8)；扩散把 a 变成 2·平均值−a。目标振幅因此变成 2.5/√8，平方得到 25/32。'))

def grover_story(lang,demo):
    t,p,m,table=helpers(lang)
    body=p(t('Think of a lock: you do not know the combination, but you can test a proposed one. Grover turns that test into a reversible gate, then makes a matching result more likely to be measured. It needs no hidden period.',
             '想象一把密码锁：你不知道密码，但给你一个候选就能试出对不对。Grover 把“试一下”变成可逆线路，再提高测到匹配项的概率。它不需要隐藏的周期。'))
    body+=heading(t('1. A sign flip marks the match; reflection amplifies it','1. 先用负号标记，再用反射放大'))+amplitude_steps(lang)
    body+=figures(lang,
        ('grover-nonmatch',t('A nonmatch moves toward zero','不匹配项：向零靠近'),
         t('The oracle leaves this amplitude at +0.3536. Reflect it across the new mean: 2×0.2652−0.3536 ≈ 0.1768.',
           'Oracle 不改变这项的振幅 +0.3536。以新平均值为镜面反射：2×0.2652−0.3536 ≈ 0.1768。')),
        ('grover-match',t('The marked state moves well above the mean','匹配项：跨过平均值，振幅升高'),
         t('The oracle has already changed +0.3536 to −0.3536. The same reflection gives approximately 0.8839; the probability is its square. The dots are schematic.',
           'Oracle 已把 +0.3536 改为 −0.3536。同一次反射得到约 0.8839，平方才是测量概率。图中点位是示意，不按比例。')))
    body+=p(t('There is only one reflection for the whole register, not a separate gate for each candidate. Squaring the sizes gives one term of 25/32 and seven terms of 1/32. If the test marks no states, the uniform state stays uniform; amplification cannot create a solution.',
              '整个寄存器只做一次反射，不是每个候选各做一次门操作。振幅平方后，一项是 25/32，七项各是 1/32。若测试没有标记任何状态，均匀态就保持均匀，放大步骤不会凭空造出解。'))
    body+=heading(t('2. Why not measure after one round?','2. 一轮已经看出差别，为什么不直接测？'))+p(t(
        'A simulator can display all amplitudes. Real hardware returns only one sampled label. With eight candidates, 78.125% is already good. With a million candidates and one match, one full iteration gives about 9 in a million. The target is more likely than any single wrong answer, but wrong answers together still dominate.',
        '模拟器能把所有振幅画出来，真实硬件一次只给一个抽中的编号。8 个候选时，78.125% 已经很高；100 万个候选只有一个匹配时，完整做一轮也只有约百万分之九。目标比任意一个错误项都容易测到，但所有错误项加在一起仍占绝大多数。'))
    body+=figures(lang,('grover-measurement',t('One run yields one bit string','运行一次，只读到一个比特串'),
        t('0101 is an illustrative sample. It is not the target label of the eight-state example. Estimate probabilities by repeating the preparation and circuit; measuring the same collapsed state is not a new sample.',
          '0101 只是一次采样的示意，不是上面八个候选里的目标编号。要估计概率，需每次重新制备状态并运行线路；重复测量已坍缩的同一状态不算新样本。')))
    body+=demo
    body+=disclosure(t('The rotation explains the square-root speedup','展开：平方根加速从哪里来？'),
        original_gallery(lang,('grover-amplitude-rotation',t('Two reflections make a rotation','两次反射合成一次旋转'),
          t('Each complete round rotates the state by 2θ in the good/bad plane. Too many rounds rotate past the target.','每完整做一轮，就在匹配／不匹配的平面上旋转 2θ；做过头就会转离目标。')))+
        m('sin²θ = M/N\nP(success after k rounds) = sin²((2k+1)θ)\nFirst peak: k ≈ π/(4θ) − ½\nOne match, one round: P₁ = (3 − 4/N)²/N')+
        p(t('N is the search space and M the number of matches. The first peak takes on the order of √(N/M) rounds, versus N/M unchecked candidates in a classical unstructured search. If M is unknown, a different iteration schedule is needed. Restarting the circuit after every single round does not accumulate rotations.',
            'N 是候选数，M 是匹配数。首峰需要约 √(N/M) 轮；经典无结构搜索要试约 N/M 个候选。M 不知道时，要调整迭代策略。每轮都测量并重新准备状态，不能累积旋转。')))
    body+=heading(t('3. What the test checks for AES and hashes','3. 换成 AES 或哈希，线路在检查什么？'),'grover-aes-hash')
    body+=original_figure(lang,'depth-oracle',t('The oracle tests candidates; it does not know the key','Oracle 检查候选，不预先知道密钥'),
        t('A real oracle computes the predicate, flips the phase on a match, then reverses the computation to clear temporary qubits. Diffusion comes after that.',
          '真实 Oracle 先算判定值，匹配时翻转相位，随后反算清理临时量子位。最后才做扩散反射。'),
        ('grover-aes-oracle',t('AES: does this key reproduce the ciphertext?','AES：这个候选密钥算出的密文对不对？'),
        t('Encrypt a known plaintext under the candidate key and compare with the known ciphertext. Multiple pairs may be needed to rule out false matches.','用候选密钥加密已知明文，再比较已知密文。可能要用多对明密文排除偶然匹配。')))
    body+=table([t('Problem','问题'),t('What counts as a match?','什么算匹配？'),t('Ideal query scale, not runtime','理想查询量级，不是耗时')],[
        ['AES-128 / AES-256',t('The key agrees with enough plaintext/ciphertext pairs','密钥符合足够多的明密文对'),'O(2⁶⁴) / O(2¹²⁸)'],
        [t('n-bit hash preimage','n 位哈希原像'),t('H(x) equals one fixed target digest','H(x) 等于一个指定摘要'),'O(2ⁿ⁄²)'],
        [t('n-bit hash collision','n 位哈希碰撞'),t('Two different inputs share any digest','两个不同输入摘要相同，不指定摘要'),t('Different task: BHT O(2ⁿ⁄³) with coherent lookup and large storage in its model','另一种任务：BHT 在其模型中需相干查找和大量存储，O(2ⁿ⁄³)')]])
    body+=p(t('An oracle query can contain millions of gates. AES and hash preimages get a square-root query shortcut, not the polynomial-time algorithm that Shor gives for factoring and discrete logs.',
        '一次 Oracle 查询也可能包含数百万个门。AES 密钥搜索和哈希原像得到的是查询次数的平方根加速，和 Shor 对分解、离散对数的多项式时间解法不同。'))
    suffix='.zh' if lang=='zh' else ''
    return body+'<p class="algorithm-references">'+link(t('AES resource estimate','AES 量子资源估算'),'https://arxiv.org/abs/1512.04965')+' · '+link(t('BHT collision search','BHT 碰撞搜索'),'https://arxiv.org/abs/quant-ph/9705002')+' · '+link(t('See why a collision is not a fixed target','图解：为什么找碰撞不等于找固定目标'),f'https://shundazhang.github.io/cryptography-basics/hashes{suffix}.html#quantum-hash-goals')+'</p>'

def hardware(lang):
    t,p,m,table=helpers(lang)
    willow='https://www.nature.com/articles/s41586-024-08449-y'
    helios='https://arxiv.org/abs/2610.24077'
    gpu='https://www.quantinuum.com/blog/quantinuum-demonstrates-real-time-decoding-with-universal-logic'
    nighthawk='https://newsroom.ibm.com/2026-11-11-ibm-quantum-nighthawk-demonstrates-new-levels-of-speed-and-quality%2C-with-plans-to-scale-beyond-1%2C000-qubits-in-2027'
    rsa='https://arxiv.org/abs/2611.08907'
    ecc='https://arxiv.org/abs/2609.05625'
    ecc_width='https://arxiv.org/abs/2607.13816'
    aes='https://arxiv.org/abs/1512.04965'
    body=p(t('For Shor or Grover, look at reliable logical qubits first. Then ask how long the machine can keep them working and which gates it can execute. The number of physical qubits tells you the hardware scale, not the size of the algorithm it can run.',
             '要判断能不能跑 Shor 或 Grover，先看有多少可靠的逻辑量子比特，再问它们能持续做多久、能做哪些门。物理比特数说明硬件规模，不等于能跑多大的算法。'))
    body+=visual(lang,'depth-qec',t('From hardware to one useful computation','从一台设备到一次可用的计算'),[
        (t('Physical qubits','物理量子比特'),t('Noisy devices: circuits, ions or atoms','有噪声的超导电路、离子或原子'),''),
        (t('Encode and correct','编码与纠错'),t('Measure error checks, decode and track corrections without reading the encoded value','测量错误征兆、解码并跟踪纠正，不直接读取编码值'),'accent'),
        (t('Run a logical circuit','运行逻辑线路'),t('Need width, low error per operation, depth and non-Clifford gate supply','同时需要足够宽度、低操作错误率、深度和非 Clifford 门供应'),'caution')],
        t('Think “redundancy plus error checks,” as in ECC memory, not copies of an unknown quantum state.',
          '可借用 ECC 内存的“冗余＋错误检查”直觉，但这不是复制未知量子态。'))
    body+=heading(t('What to look for in a spec sheet','读规格表，重点看什么？'))+table(
        [t('Metric','指标'),t('Question it answers','它回答的问题')],
        [(t('Logical width','逻辑比特宽度'),t('How many protected qubits can take part in the same computation?','同一次计算里，能用多少受保护的比特？')),
         (t('Gate count and depth','门总数和深度'),t('Count is total work. Depth counts sequential layers after parallel scheduling. Neither is automatically a runtime.','总数是总工作量；深度是并行安排后仍须顺序执行的层数。二者都不直接等于耗时。')),
         (t('Error and throughput','错误率和吞吐'),t('Per memory cycle, per Clifford, and per non-Clifford gate are different units. Note cycle time, decoding and the rate of producing logical resources such as magic states.','每存储轮、每 Clifford 门和每非 Clifford 门的错误率不是同一个单位；还要看周期、解码与魔法态等逻辑资源的供应速度。'))])
    body+=disclosure(t('Example: a larger surface-code patch is not more logical qubits','算例：表面码块变大，逻辑比特并没有变多'),
        p(t('A common rotated planar patch idealization has d² data qubits and d²−1 syndrome qubits. One patch encodes one logical qubit. Below threshold, increasing d can suppress logical errors. This model omits routing, spare sites, magic-state factories and other system overhead.',
            '常见的旋转平面表面码块可用 d² 个数据位、d²−1 个征兆测量位来说明。一块仍只编码一个逻辑比特。低于阈值时，增大码距 d 可降低逻辑错误率。这里不计路由、备用位、魔法态工厂等整机开销。'))+
        table([t('Distance d','码距 d'),t('Data + checks','数据位＋测量位'),t('Encodes','编码')],[('3','9 + 8 = 17','1'),('5','25 + 24 = 49','1'),('7','49 + 48 = 97','1')])+
        p(t('Willow used a 101-qubit distance-7 implementation on a 105-qubit processor, including implementation overhead, and reported 0.143% logical memory error per error-correction cycle. Do not use 97 to replace the measured device count.',
            'Willow 的 105 比特处理器用 101 位实现距离 7 的实验（含实现开销），报告每个纠错周期 0.143% 的逻辑存储错误率。不要用公式里的 97 代替实测设备口径。')))
    body+=heading(t('What has actually been shown?','现在实际做到了哪一步？'),'hardware-evidence')+p(t(
        'There is no single “most powerful” number. The following are examples of different capabilities, not a league table.',
        '目前没有一个可通用的“最强”数字。下表是几种能力的代表结果，不是排名。'))+table([t('System','系统'),t('Reported result','公开结果'),t('What that result does not show','不能由此推出')],[
        (link('Google Willow',willow),t('Logical memory · below-threshold distance scaling; 101 physical qubits for the distance-7 result','逻辑存储 · 误差随码距增大而下降；距离 7 实验用 101 个物理位'),t('Not 101 logical qubits or a long universal circuit','不是 101 个逻辑位，也不是长通用线路')),
        (link('Quantinuum Helios',helios)+' · '+link(t('Dec 2026 result','2026 年 12 月结果'),gpu),
         t('Two distinct experiments: distance-7 color-code memory at about 5×10⁻⁶ error per round; a separate demonstration of universal operations and real-time decoding with 8 logical qubits encoded in 30 physical qubits.',
           '两项不同实验：距离 7 色码存储每轮错误率约 5×10⁻⁶；另一项在 30 个物理比特编码的 8 个逻辑比特上演示通用操作与实时解码。'),
         t('The memory error rate is not the error rate of those universal gates.','存储错误率不能拿来当通用门的错误率。')),
        (link(t('6,100-atom tweezer array','6,100 原子光镊阵列'),'https://arxiv.org/abs/2403.12021'),
         t('Physical scale · trapped more than 6,100 neutral atoms with coherence measurements.','物理规模 · 捕获超过 6,100 个中性原子并测量相干性。'),
         t('Not 6,100 fault-tolerant logical qubits.','不是 6,100 个容错逻辑位。')),
        (link('IBM Nighthawk r2',nighthawk),t('Vendor benchmark · 120 programmable qubits and circuits with over 7,500 operations under its benchmark.','厂商基准 · 120 个可编程量子位，厂商报告可处理超过 7,500 个操作的基准线路。'),
         t('Not 7,500 fault-tolerant logical gates. Starling’s 2029 target is a roadmap item.','不是 7,500 个容错逻辑门；Starling 的 2029 目标仍是路线图。'))])
    body+=heading(t('What would a cryptographic workload take?','密码学规模的任务要多少资源？'),'hardware-budget')+table(
        [t('Example workload','任务例子'),t('Logical circuit estimate','逻辑线路估算'),t('How to read it','如何读')],
        [(link('Shor · RSA-2048',rsa),t('About 1,450 logical qubits and 2.99×10⁹ Toffolis in one design (Nov 2026 preprint).','一个设计约 1,450 个逻辑位、2.99×10⁹ 个 Toffoli 门（2026 年 11 月预印本）。'),
          t('One width–gate trade-off, not measured hardware. An independent 2025 model gives <1 million noisy qubits and <1 week under stated assumptions.','是宽度和门数的一种取舍，不是硬件实测。另一个 2025 年模型在特定假设下给出少于百万物理位、不到一周。')+' '+link('Gidney 2025','https://arxiv.org/abs/2505.15917')),
         (link('Shor · ECDLP-256',ecc),
          t('About 1,450 logical qubits and 4×10⁷ Toffolis in one 2026 trapped-ion study. A different space-optimized construction gives 835 logical qubits.','2026 年一项离子阱研究估计约 1,450 个逻辑位、4×10⁷ 个 Toffoli；另一套偏重省空间的构造给出 835 个逻辑位。')+' '+link(t('Width study','宽度估算'),ecc_width),
          t('Do not combine the width from one design with the gate count from another.','不能把一篇论文的宽度和另一篇论文的门数拼在一起。')),
         (link('Grover · AES-128',aes),
          t('Historical concrete circuit: 2,953 logical qubits and ≈9.24×10²⁵ T gates for the full search.','一个早期的具体实现：2,953 个逻辑位，完整搜索约 9.24×10²⁵ 个 T 门。'),
          t('Not a minimum. Repeating a costly reversible test about 2⁶⁴ times dominates; T gates and Toffoli counts are not interchangeable.','不是下限。主要开销来自把代价不低的可逆判定重复约 2⁶⁴ 次；T 门和 Toffoli 门数量不能直接等同。'))])
    body+=p(t('As of 11 December 2026, none of these experiments demonstrates breaking RSA-2048, a 256-bit ECC key, or AES-128. A serious comparison needs the full circuit, required success probability, logical error rates and elapsed-time model.',
              '截至 2026 年 12 月 11 日，上述实验都没有演示破解 RSA-2048、256 位 ECC 密钥或 AES-128。判断距离还差多远，需要把完整线路、目标成功率、逻辑错误率和耗时模型放在一起。'))
    return '<section class="guide-section algorithm-section" id="hardware"><div class="guide-heading"><span>HARDWARE / 2026-12-11</span><h2>'+t('Can today’s machines run these workloads?','现在的机器跑得动这些算法吗？')+'</h2></div>'+body+'</section>'
