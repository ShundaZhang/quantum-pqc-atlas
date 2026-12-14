"""PQC transition: separate key exchange, authentication and migration policy."""
from html import escape
from learning_content import math, p, section, table, translator
from lesson_figure import figures


def sources(lang, *items):
    t = translator(lang)
    links = ' · '.join(f'<a href="{url}" target="_blank" rel="noopener noreferrer">{escape(label)} ↗</a>'
                       for label, url in items)
    return f'<p class="algorithm-references">{t("Primary sources: ", "一手资料：")}{links}</p>'


def heading(anchor, title):
    return f'<h3 id="{anchor}">{escape(title)}</h3>'


def flow(title, *cards):
    return f'<ol class="hybrid-flow" aria-label="{escape(title)}">' + ''.join(
        f'<li><b>{escape(label)}</b><span>{escape(description)}</span></li>'
        for label, description in cards) + '</ol>'


def hybrid(lang):
    t = translator(lang)
    body = '<p class="algorithm-review">' + t('Protocol references checked 14 December 2026.', '协议资料核验于 2026 年 12 月 14 日。') + '</p>'
    body += p(t(
        'During migration we face two different uncertainties: a future quantum computer could break established public-key algorithms; new post-quantum designs can still be broken by classical cryptanalysis. A post-quantum/traditional (PQ/T) hybrid addresses both by using two components for the same cryptographic job, not by putting two unrelated algorithms in the same application.',
        '迁移时要同时面对两种不确定性：未来的量子计算机可能破解成熟的公钥算法，而新的后量子算法也可能被经典数学分析攻破。后量子／传统混合（PQ/T hybrid）让两个组件承担同一项密码学任务，而不是在同一应用里随便用上两种算法。'))
    stops = [('hybrid-join', t('How two secrets become one', '两个秘密如何合成一个')),
             ('hybrid-deployments', t('Protocol examples', '实际协议')),
             ('hybrid-signatures', t('Hybrid signatures', '混合签名')),
             ('sike-case', t('SIKE case study', 'SIKE 案例')),
             ('hybrid-qday', t('From hybrid to PQ-only?', '何时转向纯 PQC？'))]
    body += '<div class="algorithm-quicklinks">' + ''.join(f'<a href="#{k}">{label}</a>' for k,label in stops) + '</div>'
    body += table([t('Combination','组合'),t('What it does','它做的事'),t('Is it a same-role hybrid?','是同用途的混合吗？')], [
        ['X25519 + ML-KEM-768', t('Two contributions to one shared secret.','两路贡献共同建立一个共享秘密。'), t('Yes, in a defined hybrid key exchange.','是，前提是按规定组成混合密钥交换。')],
        ['Ed25519 + ML-DSA', t('Two signatures for the same object; both must verify in a composite profile.','两路为同一对象签名；在组合签名规范中，两份都要验过。'), t('Yes, in a defined composite signature.','是，前提是按规定组成组合签名。')],
        ['Ed25519 + ML-KEM', t('Ed25519 authenticates; ML-KEM establishes a secret.','Ed25519 做认证，ML-KEM 建立共享秘密。'), t('No. Putting them in one handshake does not hybridize either job.','不是。同一个握手用到两者，不等于任一用途变成混合。')],
        ['ML-KEM → AES-GCM', t('Public-key establishment supplies symmetric traffic keys via a KDF.','公钥机制建立秘密，经 KDF 派生对称会话密钥。'), t('KEM + symmetric encryption, not a PQ/T hybrid.','这是封装加对称加密，不是 PQ/T 混合。')],
    ]) + sources(lang, ('RFC 9794 · PQ/T terminology','https://www.rfc-editor.org/rfc/rfc9794.html'))

    body += heading('hybrid-join', t('Two contributions, one set of traffic keys','两路秘密，派生一套流量密钥'))
    body += p(t(
        'Think of two inputs to the same key schedule. X25519 uses both parties’ ephemeral shares to derive S₁. Separately, the KEM recipient publishes an encapsulation key; the sender encapsulates, returning a ciphertext and S₂, and the recipient decapsulates to recover S₂. Public shares and KEM ciphertext travel on the wire; S₁ and S₂ do not.',
        '把它想成同一套密钥派生流程的两路输入。X25519 用双方的临时公钥得到 S₁。另一边，KEM 接收方给出封装公钥，发送方封装得到密文和 S₂，接收方再解封得到同一个 S₂。线上传的是公钥和 KEM 密文，不是 S₁、S₂。'))
    body += figures(lang, ('hybrid-kem', t('Two branches feed one key schedule','两路分支进入同一套密钥派生流程'),
        t('A conceptual diagram. S₁/S₂ label the two roles, not byte order. TLS feeds the specified combined secret into its key schedule and derives distinct traffic keys tied to the handshake.',
          '这是概念图，S₁／S₂ 只标两路来源，不代表线上或派生时的字节顺序。TLS 按规范将组合秘密输入密钥派生流程，得到绑定握手的多把流量密钥。')))
    body += math(t('Teaching model: traffic_keys ← KeySchedule(Combine(S₁, S₂), transcript, …)',
                   '教学模型：流量密钥 ← KeySchedule(Combine(S₁, S₂), 握手记录, …)'))
    body += p(t(
        'The goal is conditional: the specified combiner should retain the target secrecy property when one contribution remains secure under the relevant adversary model, including the treatment of malicious inputs. This is not additive security, and it is not a guarantee for arbitrary concatenation or XOR. Use the specification’s ordering, encodings, validation and domain separation. Fresh independent contributions and correct transcript binding matter; shared RNG failures, side-channel leaks or endpoint compromise can defeat both branches.',
        '安全目标有前提：在规定的攻击模型和恶意输入处理条件下，只要一路仍安全，规范定义的组合器应能保住所需的保密属性。这不是把两个安全位数相加，也不意味着任意拼接或异或都安全。应遵循规范的顺序、编码、校验和域分离。两路贡献需要新鲜且独立，握手记录也要正确绑定；共用随机源出错、侧信道泄漏或端点被攻破，都可能一次影响两路。'),
        t('Negotiating either a hybrid group or a classical group for compatibility is different: a session that actually selects the classical-only group has no PQ contribution. A policy that requires PQ protection must reject classical-only negotiation, not silently retry with it.',
          '为了兼容而同时支持混合组和传统组，是另一回事：实际协商到纯传统组的连接没有 PQ 贡献。如果策略要求 PQ 保护，就必须拒绝纯传统组，而不是悄悄重试并降级。'))
    body += sources(lang, ('NIST SP 800-227 · §4.6','https://csrc.nist.gov/pubs/sp/800/227/final'),
                    ('RFC 9954 · TLS hybrid design','https://www.rfc-editor.org/rfc/rfc9954.html'))

    body += heading('hybrid-deployments', t('Where hybrid schemes appear','混合方案用在哪些协议里'))
    body += table([t('Protocol or design','协议或方案'),t('Example','典型组合'),t('Status and scope','状态与边界')], [
        ['TLS 1.3','X25519MLKEM768, SecP256r1MLKEM768, SecP384r1MLKEM1024',t('RFC 10024 (Standards Track) defines these three groups. Replacing key exchange does not update certificate authentication.','RFC 10024（标准轨）定义这三个组。替换密钥交换不会自动升级证书认证。')],
        ['SSH','mlkem768x25519-sha256',t('RFC 10042 (Informational). It defines key exchange, not the host-key or user-authentication algorithm.','RFC 10042（信息类）。它定义密钥交换，不定义主机密钥或用户认证算法。')],
        ['IKEv2','RFC 9370 + ML-KEM',t('RFC 9370 is the standards-track framework for multiple key exchanges. The separate ML-KEM mapping is an Internet-Draft in the RFC Editor queue.','RFC 9370 是多重密钥交换的标准轨框架；单独的 ML-KEM 映射仍是 Internet-Draft，已进入 RFC 编辑队列。')],
        ['X-Wing','X25519 + ML-KEM-768',t('An Internet-Draft for a general-purpose hybrid KEM. The same component names do not imply the same combiner or wire format as TLS.','通用混合 KEM 的 Internet-Draft；组件名称相同，不表示组合器或线上格式与 TLS 相同。')],
    ])
    body += p(t('A deployed example is Cloudflare’s TLS edge: when TLS 1.3 is enabled and the browser supports X25519MLKEM768, the hybrid group can be negotiated on the visitor-to-edge connection. The edge-to-origin connection is a separate TLS hop. Look at the actual group negotiated on each hop, not just whether a library lists ML-KEM support.',
                '一个已部署的例子是 Cloudflare 的 TLS 边缘节点：启用 TLS 1.3 且浏览器支持 X25519MLKEM768 时，访客到边缘节点可以协商混合组。边缘节点到源站是另一次 TLS 握手。检查每一段实际协商的组，不能只看密码库是否列出 ML-KEM。'))
    body += p(t('Read one real packet format: when TLS 1.3 negotiates X25519MLKEM768, the two key shares and the resulting secret use the following order. Sizes exclude TLS framing.',
                '读一遍真实报文：TLS 1.3 选中 X25519MLKEM768 时，两侧 KeyShare 与最终组合秘密按下列顺序排列。字节数不含 TLS 报文封装。'))
    body += table([t('Where','位置'), t('Order · bytes','顺序 · 字节'), t('Total','合计')], [
        ['ClientHello KeyShare',t('ML-KEM encapsulation key (1184) ‖ client X25519 share (32)','ML-KEM 封装公钥（1184）‖ 客户端 X25519 公钥（32）'),'1216'],
        ['ServerHello KeyShare',t('ML-KEM ciphertext (1088) ‖ server X25519 share (32)','ML-KEM 密文（1088）‖ 服务端 X25519 公钥（32）'),'1120'],
        [t('Key schedule input secret','输入密钥派生的秘密'),t('ML-KEM shared secret (32) ‖ X25519 shared secret (32)','ML-KEM 共享秘密（32）‖ X25519 共享秘密（32）'),'64'],
    ])
    body += p(t('Decapsulation uses the client’s secret key, which never goes on the wire. The 64 bytes are input to the TLS key schedule, not a 512-bit security claim. Handshake authentication and Finished checks bind the negotiated handshake; they do not give a classical signature quantum resistance. Other named groups need their own specification; do not extrapolate these field orders.',
                '解封使用客户端的解封私钥，私钥不上网。64 字节是输入 TLS 密钥派生流程的秘密，不代表 512 位安全性。握手认证和 Finished 校验绑定实际协商的握手，但不会让传统签名变得抗量子。其他命名组要看各自规范，不能照搬这里的字段顺序。'))
    body += sources(lang, ('RFC 10024 · §4.1–4.3','https://www.rfc-editor.org/rfc/rfc10024.html'),
                    ('RFC 10042 · SSH','https://www.rfc-editor.org/rfc/rfc10042.html'),
                    ('RFC 9370 · IKEv2','https://www.rfc-editor.org/rfc/rfc9370.html'),
                    ('IKEv2 ML-KEM draft','https://datatracker.ietf.org/doc/draft-ietf-ipsecme-ikev2-mlkem/'),
                    ('X-Wing draft','https://datatracker.ietf.org/doc/draft-connolly-cfrg-xwing-kem/'),
                    ('Cloudflare · deployed TLS','https://blog.cloudflare.com/post-quantum-visibility/'))

    body += heading('hybrid-signatures', t('Hybrid authentication is a separate decision','混合认证是另一项决定'))
    body += p(t('Hybrid signatures use two signing algorithms to authenticate the same object with the binding prescribed by a profile. In an AND profile, one valid signature is not enough. An accept-either policy can instead let the weaker component decide what an attacker can forge; having both algorithms installed does not fix that.',
                '混合签名用两种签名算法认证同一个对象，具体怎样绑定由规范规定。在 AND 模式下，只有一份验过还不够。若允许二选一，攻击者通常只需针对较弱的一路；装了两套算法并不能改变这个验证策略。'))
    body += figures(lang, ('hybrid-signatures',t('A composite signature requires both checks','组合签名要求两路验签都通过'),
        t('The two branches are a verification policy, not a wire-format specification. Real profiles bind algorithm identity and context and define exact encoding and signed inputs.',
          '两条分支表示验证策略，而不是线上格式。真实规范还定义算法标识、上下文绑定、精确编码和签名输入。')))
    body += p(t('For a concrete X.509 example, RFC 10073 specifies Composite ML-DSA, including id-MLDSA65-Ed25519-SHA512. This is not permission to attach two arbitrary signatures to a certificate: both the certificate path and its intended use must support the profile. TLS use of a composite handshake signature is separately profiled; a hybrid TLS key share does not select it.',
                'X.509 的具体例子是 RFC 10073 的 Composite ML-DSA，其中包括 id-MLDSA65-Ed25519-SHA512。这不是把任意两份签名塞进证书就行：证书链和使用证书的协议都要支持对应规范。TLS 握手如何使用组合签名要另外约定，选择混合 KeyShare 不会替你选择混合签名。'))
    body += sources(lang, ('RFC 10073 · Composite ML-DSA for X.509','https://www.rfc-editor.org/rfc/rfc10073.html'),
                    ('TLS composite signature draft','https://datatracker.ietf.org/doc/draft-reddy-tls-composite-mldsa/'))

    body += heading('sike-case', t('SIKE: the risk came from classical mathematics','SIKE：风险来自经典数学，不是量子计算机'))
    body += flow(t('From hybrid experiment to a broken candidate','从混合试验到候选算法被攻破'),
        ('2019 · CECPQ2b',t('Google and Cloudflare test SIKE/p434 + X25519 with Chrome Canary and Dev in TLS 1.3.','Google 与 Cloudflare 使用 Chrome Canary 和 Dev 试验 TLS 1.3 的 SIKE/p434 + X25519。')),
        (t('July 2022 · two events','2022 年 7 月 · 两件事'),t('SIKE enters NIST’s fourth round. Later that month, Castryck and Decru report classical key recovery.','SIKE 进入 NIST 第四轮。同月稍后，Castryck 与 Decru 公布经典密钥恢复结果。')),
        ('2025 · NIST IR 8545',t('NIST records the break; HQC is the only fourth-round candidate selected for standardization.','NIST 记录 SIKE 的失效；第四轮最后只选择 HQC 进行标准化。')))
    body += p(t('This was a real hybrid trial, not a design invented after SIKE broke or a NIST approval of SIKE. The initial report put key recovery for SIKEp434 at roughly one hour on one conventional CPU core. That is a historical result for a particular parameter set and implementation, not a speed claim for every system. The problem was with the design’s public information, not with quantum hardware, a stolen key or a TLS configuration.',
                '这是真实的混合试验，不是 SIKE 出事之后才想到的方案；进入第四轮也不等于通过 NIST 标准。早期报告中，在单个普通 CPU 核上恢复 SIKEp434 的私钥约需一小时。这个数字只描述当时的参数和实现。问题出在设计所公开的信息，不需要量子计算机，也不依赖偷到密钥或配置错误。'))
    body += '<h4>' + t('Why the endpoint picture left out the most important data','为什么只画“起点和终点”会漏掉关键数据') + '</h4>'
    body += p(t('An isogeny φ: E → E′ is a structured map between elliptic curves that preserves point addition. In the usual picture, curves are nodes and low-degree isogenies are edges. A SIDH secret specifies a hidden kernel (the points sent to the identity) and therefore a secret map. “Supersingular” is a property of a smooth elliptic curve over a finite field, not a geometric singularity. For instance, in characteristic p its geometric p-torsion is trivial, but torsion of order coprime to p still exists.',
                '同源映射 φ: E → E′ 是椭圆曲线之间保留点加法的映射。图模型中，曲线是节点，小次数同源映射是边。SIDH 私密量规定了隐藏的核（被送到单位元的点），从而决定了秘密映射。“超奇异”是有限域上光滑椭圆曲线的一项性质，并不是曲线上有尖点或自交。例如，特征为 p 时，超奇异椭圆曲线的几何 p-挠点只有单位元，但与 p 互素阶的挠点仍然存在。'))
    body += flow(t('Read the real public key, not just the endpoints','读实际公钥，而不只看端点'),
        (t('Endpoint-only picture','仅看端点的直觉'), 'E → E′'),
        (t('What SIDH also publishes','SIDH 还公开什么'), 'E′, φ(P), φ(Q)'),
        (t('Extra mathematical constraint','额外数学约束'), 'φ(aP + bQ) = aφ(P) + bφ(Q)'))
    body += p(t('Here P and Q are public torsion-basis points for the other party’s subgroup. Publishing their images lets the other party transport its subgroup through φ and complete the legitimate key agreement. Think of these images as two labeled reference points, not two more unlabeled endpoints. Because φ respects addition, the two ordered images reveal how φ acts on the whole subgroup they generate; they do not publish the secret kernel directly.',
                '这里的 P、Q 是对方所用挠点子群的公开基点。公开二者的像，是为了让对方能把自己的子群通过 φ 搬到目标曲线上，完成合法的密钥协商。可以把它们理解为两个有编号的参照点，而不是两个额外、无标签的端点。由于 φ 保持加法，两点的像暴露了 φ 在它们生成的整个子群上的作用，但并没有直接公布私密核。'),
        t('Castryck and Decru used the auxiliary point information in a higher-dimensional setting. The intuition is that a two-dimensional abelian surface need not look like a product of two elliptic curves when its polarization (a compatible geometric structure) is taken into account. The extra public data makes a product-versus-nonproduct distinction informative about the hidden map. Without these published images, the bare “find a map between two curves” problem is not the same problem. SIKE’s KEM layer did not keep that underlying SIDH information secret. This is not a result that all isogeny-based constructions are broken.',
          'Castryck 与 Decru 将这些辅助点信息放到更高维的结构中分析。直觉上，二维阿贝尔曲面考虑其极化（一种相容的几何结构）后，不一定能分解成两条椭圆曲线的乘积。有了额外公开的信息，“是乘积还是非乘积”这种原本看不到的区别，能提供关于隐藏映射的信息。没有这些辅助点像，只给两条曲线来找映射是另一道题。SIKE 在 SIDH 结构外加上 KEM 封装，也无法消除底层已公开的信息。这一结果不表示所有基于同源的方案都被攻破。'))
    body += sources(lang, ('Cloudflare · CECPQ2b trial','https://blog.cloudflare.com/the-tls-post-quantum-experiment/'),
                    ('NIST · July 2022 selection','https://csrc.nist.gov/News/2022/PQC-candidates-to-be-standardized-and-round-4'),
                    ('IACR · Castryck–Decru research record','https://eprint.iacr.org/2022/975'),
                    ('NIST IR 8545 · §3.4','https://csrc.nist.gov/pubs/ir/8545/final'))
    body += '<h4>' + t('What could the two branches still protect?','两路组合在失效后还能保护什么？') + '</h4>'
    body += table([t('What the attacker can recover','攻击者能恢复什么'),t('Recorded traffic from a correctly combined exchange','正确组合的交换中，已录制流量意味着什么')],[
        (t('SIKE only, today','只会破 SIKE（经典攻击）'),t('Pure SIKE loses its establishment secrecy. In the hybrid model X25519 can still protect the session against a classical adversary, assuming sound composition and implementation.','纯 SIKE 丢掉密钥建立的保密性；在混合模型里，如果组合与实现正确，X25519 仍可对经典对手保护会话。')),
        (t('X25519 only, if a cryptographically relevant quantum computer arrives','若出现足够强的量子机，只破 X25519'),t('A still-secure PQ component (for example, ML-KEM under its assumptions) can protect against passive “harvest now, decrypt later.” Broken SIKE cannot play that role. Neither case upgrades classical authentication.','若后量子组件仍安全（例如 ML-KEM 在其假设成立时），可以抵御被动的“现在收集、未来解密”。已破的 SIKE 不能承担这项职责。无论哪种情形，传统认证都没有被升级。')),
        (t('SIKE and X25519, even at different times','两路都能破，哪怕时间不同'),t('A recording contains the public data of both branches. If both secrets become computable, the hybrid exchange no longer protects that recording. A later migration does not repair it.','录制报文里保存着两路的公开数据。如果后来两路秘密都可计算，原有混合交换就不再保护这份录制。事后升级不能修复旧记录。')),
    ])
    body += p(t('These are consequences of the security model, not an audit of 2019 traffic or advice to keep using SIKE. A passive recorder is also different from an active attacker who can forge a classical server signature and impersonate an endpoint. For active quantum resistance, authenticate with a suitable PQ or hybrid profile as well.',
                '这张表说明的是安全模型，不是对 2019 年会话逐一审计，也不是继续使用 SIKE 的建议。被动录包者还不同于能伪造传统服务端签名并冒充端点的主动攻击者；要抵御主动量子攻击，认证也要采用适合的 PQ 或混合规范。'))

    body += heading('hybrid-qday', t('Do we switch to PQ-only on Q-Day?','到了 Q-Day 就一律切换纯 PQC 吗？'))
    body += p(t('No date automatically changes the policy. Q-Day is shorthand for the arrival of a cryptographically relevant quantum computer, not a known deadline. Long-lived data can need protection now. A robust hybrid with a sound PQ branch can still serve its confidentiality goal after the traditional branch falls against quantum adversaries; the traditional branch no longer provides a second quantum-resistant barrier.',
                '没有一个日期会自动改写部署策略。Q-Day 指能够威胁现用密码的量子计算机出现，并不是已知期限。需要长期保密的数据今天就可能需要保护。传统一路对量子对手失效后，只要 PQ 一路仍安全且组合正确，混合方案仍可达到相应的保密目标；只是传统一路不再是抗量子的第二道屏障。'),
        t('Decide separately for key exchange and authentication. Check data lifetime, application profile and policy, validated libraries, certificate chains, loss of interoperability, wire-size budgets, monitoring and explicit downgrade rules. Standalone PQC can be appropriate when the profile permits it and deployments are ready. Two different PQ families can diversify assumptions, but correlated failures, size and complexity still matter; two parameter sets of the same primitive are not independent insurance.',
          '密钥交换和认证应分别规划。评估数据保护期、应用规范和策略、已验证的库、证书链、互操作影响、报文大小、协商监测和降级规则。当规范允许、部署也准备好时，纯 PQC 可以是合理选择。两种不同 PQ 路线能分散假设，但仍要考虑共同故障、尺寸和复杂度；同一算法的两套参数不是两份独立保险。'))
    return section(lang, 'hybrid', '09', t('Hybrid PQC in transition: what survives if one component breaks?', '过渡期的混合 PQC：一条路线失效后，还能保护什么？'), body)
