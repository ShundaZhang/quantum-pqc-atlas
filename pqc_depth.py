"""Worked explanations layered onto the existing key/operation reference."""
from learning_diagrams import svgframe
from quantum_depth import helpers, heading, visual, link, original_figure, disclosure

def detail(lang, ident):
    t,p,m,table=helpers(lang)
    if ident=='landscape':
        body=heading(t('Follow the secret through the protocol','沿着共享秘密看协议'),'kem-vs-exchange')
        body+=original_figure(lang,'depth-kem',t('Encapsulation is not bulk encryption','封装不是批量加密'),
            t('The KEM alone does not authenticate the peer; the protocol still specifies authentication and key derivation.',
              'KEM 本身不认证对端；认证和密钥派生仍由协议规定。'),
            ('kem-step-sequence','KeyGen / Encaps / Decaps',
             t('Alice sends her encapsulation key. Bob returns encapsulation ciphertext C, not the shared secret K; Alice decapsulates with her private key.',
               'Alice 发送封装公钥。Bob 返回封装密文 C，而不是共享秘密 K；Alice 用私钥恢复相同的 K。')))
        body+=p(t('Use a protocol-defined transcript, authentication and key derivation. A hybrid KEM must use the protocol’s specified combiner, not an improvised concatenation or fallback. For signatures, the message is authenticated rather than encrypted.','由具体协议定义会话记录、认证和密钥派生。混合 KEM 要用协议规定的组合方式，不能随意拼接或回退。签名认证的是消息，并不加密消息。'))
        body+='<p class="algorithm-references">'+link('NIST SP 800-227', 'https://csrc.nist.gov/pubs/sp/800/227/final')+' · '+link('RFC 9958','https://datatracker.ietf.org/doc/html/rfc9958')+'</p>'
    elif ident=='ml-kem':
        body=heading(t('Worked example: what cancels, what survives','手算例：消掉什么、剩下什么'),'mlkem-worked')
        body+=m('Toy Z₁₇ (scalars, not ML-KEM parameters):\nA=5, s=2, e=1 → t=11\nr=3, e₁=1, e₂=0, Encode(1)=8\nu=16;  v=11·3+0+8 ≡ 7\nv−su ≡ 7−32 ≡ 9 = 8 + 1    (mod 17)')
        body+=p(t('The large term A·s·r is in both quantities and cancels. The residual is e·r+e₂−s·e₁=1, so 9 still decodes to the neighborhood of 8 rather than 0. Real ML-KEM uses polynomial vectors, exact rounding and compression, with carefully chosen distributions; this scalar example does not establish correctness or security of the standard.',
          '大项 A·s·r 同时出现在两边，被相减消掉。残差 e·r+e₂−s·e₁=1，所以 9 仍在 8 附近，而不是 0 附近。实际 ML-KEM 用多项式向量、精确定义的舍入压缩及采样分布；标量例子不能证明标准的正确性或安全性。'))
        body+=visual(lang,'depth-mlkem',t('A ciphertext is tested by reconstructing it','用重构密文来检查收到的密文'),[
          (t('Recover m′','恢复 m′'),t('Use the internal decryption operation','用内部解密运算'),''),
          (t('Reconstruct c′','重构 c′'),t('Regenerate encryption coins from m′ and the encapsulation-key hash','从 m′ 和封装公钥摘要重建加密随机材料'),'accent'),
          (t('Choose the secret','选择共享秘密'),t('If c=c′ use the candidate key; otherwise implicitly select J(z∥c)','若 c=c′ 用候选密钥，否则隐式选用 J(z∥c)'),'caution')],
          t('This is for correctly formed inputs reaching the internal decapsulator; external input checks still apply. No validity oracle should be exposed by branching or timing.','适用于已通过外部输入检查、进入内部解封装的输入；分支或时序不能泄露密文是否通过检查。'))
    elif ident=='ml-dsa':
        body=heading(t('Why the verifier needs high bits, not the secret','为什么验证者需要高位，不需要私钥'),'mldsa-worked')
        body+=m('Unrounded scalar example (not an ML-DSA parameter set):\nA=7, s₁=2, s₂=1 → t=15\ny=4, c=1 → w=28, z=6\nAz−ct = 42−15 = 27 = w−1')
        body+=visual(lang,'depth-mldsa',t('The challenge must match the reconstructed commitment','用恢复的承诺重新算出同一个挑战'),[
          (t('Signer commits','签名者先承诺'),t('w=Ay; hash the message digest and high bits to get a challenge seed','w=Ay；对消息摘要与高位哈希，得到挑战种子'),''),
          (t('Signer responds','签名者再响应'),t('z=y+c·s₁; reject out-of-bounds candidates and transmit a hint','z=y+c·s₁；拒绝超界候选，并传输 hint'),'accent'),
          (t('Verifier reconstructs','验证者重构'),t('Use t₁ and the hint to recover high bits; check norms, encoding and challenge','使用 t₁ 与 hint 恢复高位；检查范数、编码及挑战值'),'')],
          t('In the actual scheme the public key holds the rounded t₁, not the full t in the arithmetic illustration.','实际方案公钥包含舍入后的 t₁，不是手算例里的完整 t。'))
        body+=p(t('A small change from 28 to 27 need not preserve a high-bit bucket near its boundary. The construction uses specified rejection bounds and hints to deal with the actual decomposition, and rejection sampling limits statistical leakage about the secret. Hints are not truncated private keys.','28 到 27 看似只差 1，但恰逢分桶边界时高位可能变掉。真实构造用规定的拒绝边界和 hint 处理分解，拒绝采样还控制关于秘密的统计泄漏。hint 不是截断私钥。'))
    elif ident=='slh-dsa':
        body=heading(t('Trace one signature through the hypertree','沿着超树验完一份签名'),'slh-trace')
        body+=visual(lang,'depth-slh',t('Each recovered root becomes the next message','每层恢复的根成为上一层的待认证消息'),[
          ('R + H_msg',t('Hash the message and public context; split the result into FORS digest, tree and leaf index','哈希消息与公开上下文，拆出 FORS 摘要、树索引和叶索引'),''),
          ('FORS',t('Recover one selected leaf per tree, climb its path and compress the recovered roots','每棵小树恢复一个选定叶，沿路径算根，再压缩所有根'),'accent'),
          ('Hypertree',t('Recover WOTS+ public key from the child value, climb the layer, repeat until PK.root','由子层值恢复 WOTS+ 公钥，沿树上行，逐层重复直至 PK.root'),'')],
          t('The verifier consumes signatures and sibling nodes; it never receives the private seeds.','验证者只读取签名材料和兄弟节点，从来不接收私有种子。'))
        body+=p(t('Do not confuse FORS with WOTS+: FORS selects leaves from several small trees; WOTS+ uses chain positions to authenticate a fixed-length value. Addresses and the public seed separate hash uses. The digest-derived selection replaces a durable counter, but it does not license intentional reuse of one-time secrets or ignoring parameter limits.','不要把 FORS 和 WOTS+ 混淆：FORS 在多棵小树中选叶；WOTS+ 用哈希链位置认证定长值。地址与公开种子分离不同哈希调用。由摘要选位置取代了持久化计数器，但不代表可故意重用一次性秘密或忽略参数限制。'))
        body+='<p class="algorithm-references">'+link(t('SP 800-230 initial draft: separate limited-use parameter work','SP 800-230 初稿：独立的受限用途参数工作'),'https://csrc.nist.gov/pubs/sp/800/230/ipd')+'</p>'
    elif ident=='fn-dsa':
        body=heading(t('A public equation is easy; a short solution is not','满足公开等式容易，找到短解不容易'),'falcon-coset')
        body+=visual(lang,'depth-falcon',t('A lattice coset, with a shortness requirement','格陪集加上一道“短”的约束'),[
          (t('Hash to a target','哈希成目标'),t('Salt and message define a point c','随机盐和消息确定目标 c'),''),
          (t('Sample near the origin','在原点附近采样'),t('The private NTRU basis enables sampling a short representative of the target coset','私有 NTRU 基允许在目标陪集中采样短代表元'),'accent'),
          (t('Verify without the basis','不需要私有基即可验证'),t('Reconstruct the missing component from h and c; check the joint norm','用 h、c 恢复另一分量，再检查联合范数'),'')],
          t('A valid signature is a suitably distributed short solution, not just any solution and not necessarily the closest point.','有效签名是符合分布要求的短解，不是任意解，也不要求精确最近点。'))
        body+=p(t('The pair (c,0) trivially satisfies the congruence but will generally violate the norm bound when represented by centered coefficients. A small trapdoor basis enables Gaussian sampling; rounding to one deterministic nearest point instead is not equivalent and can expose information about that basis. Treat Falcon submission encodings separately from future FN-DSA encodings.','(c,0) 显然满足同余式，但用中心化系数表示后通常过不了范数检查。短陷门基让高斯采样可行；简单取确定性的最近点并不等价，还可能暴露基的信息。Falcon 提交版本的编码不能当作未来 FN-DSA 编码。'))
    elif ident=='hqc':
        body=heading(t('Where algebra stops and error correction starts','代数消元之后，纠错从哪里开始'),'hqc-decoding')
        body+=visual(lang,'depth-hqc',t('Read the receiver in reverse coding order','接收方按编码的反序处理'),[
          (t('Cancel the mask','消掉大掩码'),t('v ⊕ T(u·y) leaves a codeword plus sparse residual error','v ⊕ T(u·y) 留下码字和残余低重量错误'),''),
          (t('Inner then outer decode','先内码，后外码'),t('Repeated Reed–Muller decoder estimates symbols; Reed–Solomon corrects symbol errors','重复 Reed–Muller 内码估计符号，再由 Reed–Solomon 外码纠正符号错'),'accent'),
          (t('Check the KEM binding','校验封装绑定'),t('Use the recovered message and salt to reconstruct the ciphertext; implicitly reject an invalid result','用恢复的消息与盐重构密文，对不匹配结果作隐式拒绝'),'')],
          t('The outer and inner codes are public. The secret controls how noisy the decoder’s input is, not which decoding algorithm it runs.','外码和内码都是公开的；秘密影响解码器输入的噪声，而不是解码算法本身。'))
        body+=p(t('Think of the residual as bit flips, not coefficients that are numerically small: in a binary ring, 1+1=0. Residuals can overlap and cancel, but the error budget is probabilistic. This is distinct from noise rounding in ML-KEM and from encrypting with a secret error-correcting code.','把残差看作位翻转，不是数值较小的系数：二元环里 1+1=0。残余错误可能重叠抵消，但错误预算仍是概率性的。它既不同于 ML-KEM 的噪声舍入，也不是用秘密纠错码做加密。'))
    elif ident=='stateful':
        return lms(lang)
    else:
        return ''
    return '<div class="depth-block">'+body+'</div>'

def lms(lang):
    t,p,m,table=helpers(lang)
    body=heading(t('LMS in depth: sign one message, then prove where the key belongs','LMS 详解：先用一把一次性钥匙签名，再证明它属于这棵树'),'lms-walkthrough')
    body+=p(t('Think of the trusted LMS root as a commitment to a whole book of numbered LM-OTS public keys. Each message consumes one page q. LM-OTS authenticates the message; the Merkle path connects that page’s reconstructed public key to the root.', '把可信 LMS 根想成对一本“编号公钥册”的承诺：每签一条消息就用掉一页 q。LM-OTS 负责认证消息，Merkle 路径则把重建的这一页公钥连到根。'))
    body+=visual(lang,'depth-lms-layers',t('Two cryptographic jobs, one signature','一份签名，两项密码学任务'),[
        (t('Key generation','生成密钥'),t('For each q, hash secret chain seeds to endpoints and aggregate them into the LM-OTS public hash Kq','对每个 q，将秘密链种子哈希到终点，汇总成 LM-OTS 公钥摘要 Kq'),''),
        (t('Signing at q','用第 q 个叶签名'),t('Reserve q permanently; hash the message with C and reveal selected chain positions','持久化预留 q；用 C 随机化消息摘要，公开各链的指定中间值'),'accent'),
        (t('Verify back to the root','向上验证到根'),t('Finish every chain, reconstruct Kq and fold the authentication path in order','补完所有链，重建 Kq，再按顺序折叠认证路径'),'')],
        t('One-time limits apply to signing, not verification. Anyone with the trusted public key can verify the same signature again; the verifier needs no signer counter or private seed.','「一次性」限制签名，不限制验签。持有可信公钥的人可以重复验证同一份签名，验证者不需要签名者计数器或秘密种子。'))
    body+=heading(t('1. A tree of tickets; each ticket has many chains','1. 每个叶子是一张「一次性签名票」，每张票有多条链'))
    body+=p(t('For one leaf, the LM-OTS secret is p independent n-byte chain starters x[i] (often derived from a unique seed in an approved implementation). I is the public 16-byte tree identifier. q identifies the leaf, i the chain, and j the step. The public-key value Kq is a single hash of all endpoints with a separate domain tag, not the collection of private starters.','对某个叶子，LM-OTS 私钥是 p 个 n 字节的秘密链起点 x[i]（实现可按规范从种子派生）。I 是公开的 16 字节树标识，q 标识叶，i 标识链，j 标识步。公钥值 Kq 是在不同域标签下对全部链终点的汇总哈希，不是私密起点的集合。'))
    body+=disclosure(t('Expand the chain and public-key formulas','展开哈希链和公钥公式'),m('chain[i,0] = x[i]\nchain[i,j+1] = H(I ∥ u32(q) ∥ u16(i) ∥ u8(j) ∥ chain[i,j])\nKq = H(I ∥ u32(q) ∥ u16(D_PBLC) ∥ chain[0,2ʷ−1] ∥ … ∥ chain[p−1,2ʷ−1])'))
    body+=heading(t('2. Turn the digest into chain positions','2. 将摘要拆成各条链的位置'))
    body+=p(t('Hash the message with a fresh public value C, then turn the digest and its checksum into small numbers. Each number tells the signer where to stop on its own chain. The verifier starts from that revealed value and finishes the same chain.', '把消息和新生成的公开值 C 一起哈希，再把摘要和校验和拆成小数字。每个数字决定签名者在对应链上走到哪一步。验证者从公开的那个位置接着走到终点。'))
    body+=chain_panel(lang)
    body+=disclosure(t('Expand digest, checksum and signature encoding','展开消息摘要、校验和与签名编码'),m('Q = H(I ∥ u32(q) ∥ u16(D_MESG) ∥ C ∥ message)\nchecksum = (Σᵢ[(2ʷ−1) − digitᵢ(Q)]) << ls\na[i] = coef(Q ∥ u16(checksum), i, w)\ny[i] = chain[i,a[i]]\nLM-OTS signature = u32(ots_type) ∥ C ∥ y[0] ∥ … ∥ y[p−1]'))
    body+=p(t('C is a public, unpredictable n-byte randomizer generated by the signer and copied into the signature. It is salt-like in that it changes the digest input; it is neither a password KDF, a secret, nor a replacement for q. I, q and domain tags separate contexts. The checksum matters because hashing only moves forward: raising any digest digit without decreasing another forces the checksum integer down, meaning at least one checksum digit must move backwards.',
         'C 是签名者产生的不可预测 n 字节随机化因子，随签名公开。它像盐一样改变摘要输入，但不是密码口令 KDF，不需保密，也不能替代 q。I、q 和域标签分离上下文。校验和很重要：链只能向前算；如果仅增大某些摘要数位，不降低任何数位，校验和整数就会下降，即至少一个校验和数位必须退回。'))
    body+=original_figure(lang,'depth-lms-randomizer',t('LMS randomizer C is salt-like, but it is not a password KDF','LMS 随机化因子 C 类似盐，但不是口令 KDF'),
      t('The randomizer diagram omits I, q and D_MESG. The RFC 8554 digest formula includes all three.',
        '图中简化了随机化输入。RFC 8554 的摘要公式还包含 I、q 和 D_MESG。'),
      ('lms-password-salt',t('Password salt','口令盐'),
       t('The salt is an input to a password KDF along with the password.','盐与口令一起输入口令 KDF。')),
      ('lms-randomizer',t('LM-OTS randomizer C','LM-OTS 随机化因子 C'),
       t('Public C randomizes the message digest; it does not replace the one-time leaf index.',
         '公开的 C 随机化消息摘要，不能替代一次性叶索引。')))
    body+=p(t('Exact arithmetic illustration: for LMOTS_SHA256_N32_W4, w=4, n=32, there are 64 digest digits and 3 checksum digits (p=67, ls=4). Suppose Q is 0x3A followed by 31 zero bytes, purely to make the sum easy to verify. The first two chain positions are 3 and 10. The checksum sum is 64×15−(3+10)=947=0x3B3; the encoded checksum is 0x3B30 and contributes digits 3,11,3. This Q is a teaching input, not a message/hash test vector.',
         '精确算术示例：LMOTS_SHA256_N32_W4 的 w=4、n=32，共 64 个摘要数位加 3 个校验和数位（p=67，ls=4）。假设教学摘要 Q 为 0x3A 后跟 31 个零字节；前两条链的位置为 3 和 10。校验和求和为 64×15−(3+10)=947=0x3B3，编码后为 0x3B30，取出数位 3、11、3。这个 Q 是算术输入，不是消息哈希测试向量。'))
    body+=heading(t('3. Authenticate the LM-OTS key under an LMS root','3. 用 LMS 根认证这把 LM-OTS 公钥'))
    body+=p(t('The verifier computes Q again, finishes each chain from y[i] to its endpoint and reconstructs candidate Kq. It hashes that into the leaf, then folds the sibling nodes upward, using r parity to place left and right correctly. Compare the final candidate with trusted T[1]. For h=5 and q=2, r=34; sibling indices in signature order are 35,16,9,5,3. Check typecodes, lengths and leaf bounds before using the path.',
        '验证者重新计算 Q，把每条链从 y[i] 补到终点，恢复候选 Kq。再算叶哈希，一层层折叠兄弟节点，按 r 的奇偶决定左右顺序；最后与可信 T[1] 比较。h=5、q=2 时，从 r=34 开始，签名里兄弟节点编号依次为 35、16、9、5、3。先校验类型码、长度和 q 范围，再处理路径。'))
    tree='<path class="circuit-wire" d="M342 236L438 163L320 91 M545 236L438 163 M192 163L320 91" /><path class="circuit-wire" stroke-dasharray="4 4" d="M320 91L410 37" />'
    for x,y,n,tone in [(342,236,34,'accent'),(545,236,35,'caution'),(438,163,17,'accent'),(192,163,16,'caution'),(320,91,8,'accent'),(410,37,1,'accent')]:
        tree+=f'<g class="svg-node {tone}"><rect x="{x-40}" y="{y-19}" width="80" height="38" rx="6"/><text x="{x}" y="{y+5}" text-anchor="middle">T[{n}]</text></g>'
    body+=svgframe(lang,'depth-lms-path',t('From leaf 34 back to the trusted root','从叶 34 一路验到可信根'),tree,
      t('Green nodes are recovered; amber nodes come from the signature. First hash children (T[34], T[35]); then (T[16], T[17]). Three levels from T[8] to T[1] are condensed. Sibling order is not always current first.','绿色节点由验证者恢复，橙色节点取自签名。先对 (T[34], T[35]) 算父节点，再处理 (T[16], T[17])。T[8] 至 T[1] 的三层已折叠，并非总把当前节点放在前面。'),'132 10 477 254')
    body+=p(t('With LMS_SHA256_M32_H5 and LMOTS_SHA256_N32_W4, the public key is 56 bytes, LM-OTS signature is 2,180 bytes, and the whole LMS signature is 2,348 bytes (4+2,180+4+5×32). The tree has 32 signing slots. These sizes do not include HSS or protocol framing.','以 LMS_SHA256_M32_H5 与 LMOTS_SHA256_N32_W4 为例：公钥 56 字节，LM-OTS 签名 2,180 字节，完整 LMS 签名 2,348 字节（4+2,180+4+5×32），一棵树有 32 个签名槽。不包含 HSS 和协议封装。'))
    body+=disclosure(t('Expand the LMS public key and signature formats','展开 LMS 公钥和签名格式'),m('r = 2ʰ + q\nT[r] = H(I ∥ u32(r) ∥ u16(D_LEAF) ∥ Kq)\nT[parent] = H(I ∥ u32(parent) ∥ u16(D_INTR) ∥ T[left] ∥ T[right])\nLMS public key = u32(lms_type) ∥ u32(ots_type) ∥ I ∥ T[1]\nLMS signature = u32(q) ∥ LMOTS_signature ∥ u32(lms_type) ∥ path[0…h−1]'))
    body+=lms_cost(lang)
    body+=heading(t('5. Treat signing state like a non-replayable allocation','5. 把签名状态当作不可重放的分配记录'))
    body+=original_figure(lang,'depth-lms-state',t('Why restoring an old signer backup can be unsafe','为什么签名状态不能恢复到旧备份'),
      t('Advance state durably before releasing a signature; avoid concurrent reuse. After a crash, burn an uncertain slot rather than reusing it. Changing C does not fix a reused leaf.',
        '应先持久化推进状态再输出签名，避免并发重用。崩溃后宁可放弃状态不确定的槽，也不要重复用；更换 C 不能弥补叶子重用。'),
      ('lms-state-rollback',t('Restoring an out-of-date signing counter','恢复了过期的签名计数器'),
       t('The backup stores index 100. After 50 signatures, restoring the old snapshot can cause use of an already used leaf.',
         '备份保存索引 100，签过 50 次后，恢复旧快照可能重新使用已经用过的叶子。')))
    body+=original_figure(lang,'depth-stateful-model',t('Which signature mode must persist new state?','哪类签名必须持久化更新状态？'),
      t('This comparison is about persistent signer state, not about whether the hash function itself is stateful.',
        '这里的对比说的是签名端的持久状态，不是底层哈希函数有没有状态。'),
      ('lms-stateful',t('Stateful: LMS and XMSS','有状态：LMS、XMSS'),
       t('Signing returns a signature and advances the state that reserves the next leaf.',
         '签名输出签名值，同时推进下一可用叶索引的状态。')),
      ('slh-stateless',t('Stateless: SLH-DSA','无状态：SLH-DSA'),
       t('The signing interface has no durable next-leaf counter to update.',
         '签名接口不需要推进持久化的下一叶索引。')))
    body+=p(t('HSS uses a parent LMS tree to sign the public keys of child LMS trees. The signature carries the chain to the bottom tree, then the message signature. This permits rotation of child trees but does not remove state from any signer. XMSS uses WOTS+ and its own addressing/state rules; it is not LMS wire-compatible. SLH-DSA instead uses digest-driven selection and a different construction without a durable next-leaf counter.',
      'HSS 用上层 LMS 树签下层树的公钥。签名携带一路认证到最底层的材料，再附消息签名。这样可以换子树，但各签名者仍要维护状态。XMSS 用 WOTS+ 与自己的寻址、状态规则，编码不与 LMS 互通。SLH-DSA 使用摘要驱动选位和不同构造，不需持久化下个叶子计数器。'))
    body+='<p class="algorithm-references">'+link('RFC 8554 §4–6, Appendix F', 'https://www.rfc-editor.org/rfc/rfc8554.html#section-4')+' · '+link('NIST SP 800-208','https://csrc.nist.gov/pubs/sp/800/208/final')+'</p>'
    return '<div class="depth-block">'+body+'</div>'

def chain_panel(lang):
    t,p,m,table=helpers(lang)
    from learning_diagrams import figure
    def row(i,position):
        prefix=t('Chain','链')+f' {i}'
        board=''.join(f'<span class="{"released" if step==position else "before" if step<position else "after"}">{step}</span>' for step in range(16))
        label=t(f'Sign {position} steps; reveal y[{i}]; verify {15-position} more',f'签名算 {position} 步，公开 y[{i}]，验签补 {15-position} 步')
        return '<div class="chain-row"><strong>'+prefix+' · '+label+'</strong><div class="chain-steps" aria-hidden="true">'+board+'</div></div>'
    body=row(0,3)+row(1,10)
    return figure(lang,'depth-lmots-chain',t('Same length, a different cut point on each chain','链一样长，但每条链公开的位置不同'),body,
        t('Blue: signer side; amber: the value disclosed; green: verifier side. Only 2 of the 67 chains are shown for w=4, n=32. Verification must complete all 67 and combine their endpoints.',
          '蓝色是签名端，橙色是公开的中间值，绿色是验签端。w=4、n=32 一共有 67 条链，这里只画两条。验签必须把全部 67 条补到终点，再汇总终点值。'))

def lms_cost(lang):
    t,p,m,table=helpers(lang)
    body=heading(t('4. Number of hashes, latency, and what a cache changes','4. 签名和验签各算多久？预计算能省什么？'),'lms-cost')
    body+=p(t('For the same signature, signer and verifier split each hash chain: the signer performs aᵢ steps; the verifier performs L−aᵢ, where L=2ʷ−1. Their chain work sums to pL. Neither side is always faster; the digest and checksum move the cut points. The verifier also hashes the endpoints, the leaf and the path.',
        '对同一份签名，签名者走 aᵢ 步，验证者补 L−aᵢ 步，L=2ʷ−1。两端链计算合计 pL；摘要和校验和变了，分界位置就变，所以不能说哪端永远更快。验证者还要汇总链终点、算叶节点并一路算回根。'))
    body+=table([t('This worked example','沿用本页算例'),t('Sign · chain work','签名端 · 链计算'),t('Verify · chain work','验签端 · 链计算')],[
      ('w=4, p=67, L=15','Σaᵢ = 3+10+3+11+3 = 30','67×15−30 = 975'),
      (t('One chain with aᵢ=3','单条链 aᵢ=3'),'3','12')])
    body+=p(t('The deliberately sparse teaching digest gives an extreme split. These are hash invocations, not clock cycles or SHA-256 compression blocks. For a meaningful benchmark, separate key generation, hot/cold signing, durable counter updates and verification. Report the hash backend, message sizes, median and tail latency.',
      '教学摘要故意用了很多零，分工偏向一侧，不代表通常耗时。这里数的是哈希调用，不是时钟周期或 SHA-256 压缩块。实测时应分开测建树、热／冷缓存签名、计数器持久化、验签，并注明哈希实现、消息大小、中位数和尾延迟。'))
    body+=visual(lang,'depth-lms-cache',t('Precompute on the signer; verification stays the same','签名端提前算，验签端不变'),[
      (t('Build once','建树时'),t('Save every intermediate chain value and the tree nodes needed for paths','存下各条链的中间值和认证路径会用到的树节点'),''),
      (t('Look up on demand','签名时'),t('Reserve q, compute C and Q, read y[i] and the path, then serialize','预留 q，生成 C 并计算 Q，读取 y[i] 和认证路径，再编码输出'),'accent'),
      (t('Verify normally','验签时'),t('Complete all chains and reconstruct the trusted root with no private cache','不需要私有缓存；补完各链并重建可信根'),'')],
      t('Caching removes online chain iterations, not the message hash, durable state update, I/O or failure handling. Caching only Merkle nodes is a separate, smaller optimization.',
        '缓存省掉在线的链迭代，不省消息哈希、状态持久化、读盘或故障处理。只缓存 Merkle 节点是另一项更小的优化。'))
    body+=disclosure(t('Cache sizing and security boundary','展开：容量怎么算，缓存该怎么保护？'),
        m('Full chain table: 2ʰ × p × 2ʷ × n bytes\nFull tree values: (2ʰ⁺¹−1) × m bytes\nh=5, n=m=32, w=4, p=67 → 1,097,728 B chains + 2,016 B tree\nh=5, n=m=32, w=8, p=34 → 8,912,896 B chains + 2,016 B tree')+
        p(t('The count includes position 0 and the endpoint for every chain. Position 0 is a private starting value, so a full chain table is signing-key material. Treat it like the signing key, not like a public Merkle path. Protect its confidentiality and integrity, bind it to the correct tree and parameters, and prevent rollback or duplicate allocation of q. Cache-based latency can still vary because of lookups, I/O, and counter persistence.',
          '这包含每条链的位置 0 和终点。位置 0 就是私密起点，完整链表必须当作签名私钥材料保护，不能像公开认证路径那样分发。要保护机密性和完整性、绑定正确的树和参数、防止 q 回滚或重复分配。即便用缓存，查表、I/O 和状态持久化仍会影响耗时。')))
    return body
