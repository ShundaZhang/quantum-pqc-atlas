"""Worked SLH-DSA lesson: parameter-derived graphics, not a signing implementation."""
from html import escape

from learning_diagrams import figure
from lesson_figure import figures
from quantum_depth import disclosure, heading, helpers, link, visual

FIPS = 'https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.205.pdf'
RFC = 'https://www.rfc-editor.org/rfc/rfc8554.html'
# FIPS 205 Table 2. The SHA2 and SHAKE instantiations share these dimensions.
# name, n, total height h, layers d, FORS height a, number of trees k, NIST category
PARAMS = (
    ('128s',16,63,7,12,14,1), ('128f',16,66,22,6,33,1),
    ('192s',24,63,7,14,17,3), ('192f',24,66,22,8,33,3),
    ('256s',32,64,8,14,22,5), ('256f',32,68,17,9,35,5),
)
TOY_FORS = (1, 2, 3)
FORS_HEIGHT = 12

def wots_len(n):
    # Base 16: two message digits per byte and three checksum digits.
    return 2*n+3

def signature_parts(n,h,d,a,k):
    return (n, k*(a+1)*n, d*wots_len(n)*n, h*n)

def digest_layout(h,d,a,k):
    hp = h//d
    return [(bits,(bits+7)//8) for bits in (a*k,h-hp,hp)]

def path_siblings(tree, leaf, height):
    return tuple((tree << (height-level))+((leaf>>level)^1) for level in range(height))

def boxes(tiles, cls=''):
    return '<div class="slh-tiles '+cls+'">'+''.join(
        f'<div class="{tone}"><strong>{escape(label)}</strong><small>{escape(detail)}</small></div>'
        for label,detail,tone in tiles)+'</div>'

def forest_figure(lang):
    t,p,m,table=helpers(lang)
    def tile(index,leaf):
        # Four leaves, two intermediate nodes, one root. Highlight the selected
        # branch and the two sibling nodes read by the verifier.
        art='<svg viewBox="0 0 180 84" aria-hidden="true"><path class="slh-branch" d="M90 12L46 40 23 68M46 40L69 68M90 12L134 40 111 68M134 40L157 68"/>'
        xs=(23,69,111,157)
        nodes=[(90,12,'on-path')]+[(x,40,'on-path' if i==leaf//2 else 'sibling') for i,x in enumerate((46,134))]
        nodes += [(x,68,'leaf-picked' if i==leaf else 'sibling' if i==(leaf^1) else 'idle') for i,x in enumerate(xs)]
        for x,y,tone in nodes:
            art+=f'<circle cx="{x}" cy="{y}" r="5" class="{tone}"/>'
        for i,x in enumerate(xs):
            art+=f'<text x="{x}" y="83" text-anchor="middle">{i}</text>'
        art+='</svg>'
        title=t(f'Tree {index} · digit {leaf:02b}',f'树 {index} · 取第 {index+1} 组 {leaf:02b}')
        detail=t(f'Open leaf {leaf}: one secret and two siblings',f'打开叶 {leaf}：公开一个秘密原值和两个兄弟节点')
        return f'<div class="slh-tree"><strong>{title}</strong>{art}<small>{detail}</small></div>'
    body='<div class="slh-forest">'+''.join(tile(i,j) for i,j in enumerate(TOY_FORS))+'</div>'
    body+='<p class="slh-merge">'+t('Root₀ ∥ Root₁ ∥ Root₂ → ordered compression → PK_FORS',
                                  'Root₀ ∥ Root₁ ∥ Root₂ → 按顺序拼接、压缩 → PK_FORS')+'</p>'
    return figure(lang,'depth-slh-fors-toy',t('Toy FORS: 01 | 10 | 11 opens one leaf in each tree','玩具 FORS：01 | 10 | 11 在每棵树各打开一个叶子'),
        body,t('Orange marks the selected leaf; blue marks the two supplied siblings. The signature contains the leaf’s preimage, not just its hash. All trees participate; their roots are combined, not grafted onto one another.',
               '橙色是选中叶，蓝色是随签名携带的两个兄弟节点。公开的是叶子的哈希原值，不是只给叶子哈希。所有树都参与；各根压缩成公钥，不是把一棵树接到另一棵上。'))

def range_figure(lang):
    t,p,m,table=helpers(lang)
    items=[]
    for i in range(14):
        lo=i<<FORS_HEIGHT;hi=((i+1)<<FORS_HEIGHT)-1
        items.append((t(f'Tree {i}',f'树 {i}'),f'{lo:,}–{hi:,}',''))
    return figure(lang,'depth-slh-fors-map',t('128s: 14 parallel trees in one FORS forest','128s：一套 FORS 森林有 14 棵并列的树'),
        boxes(items,'slh-ranges'),
        t('Numbers are leaf indices within this forest. All 14 trees have height 12, hence 4,096 leaves each. The root at height 12 has index i. Neither the forest nor the hypertree is a flat allocation table.',
          '数字是本森林中的叶编号范围。14 棵树的高度均为 12，各有 4,096 个叶；在高度 12，第 i 棵树的根编号为 i。森林和超树都不是要预先存满的平面分配表。'))

def lesson(lang):
    t,p,m,table=helpers(lang)
    body='<div class="depth-block">'
    body+='<div class="algorithm-quicklinks">'+ ' '.join(link(label,'#'+anchor) for label,anchor in (
        (t('FORS layout','FORS 森林布局'),'slh-fors'),(t('Hypertree','超树'),'slh-hypertree'),
        (t('No counter','为什么无状态'),'slh-state'),(t('Sizes and speed','尺寸与速度'),'slh-parameters'),
        (t('LMS comparison','与 LMS 对比'),'slh-vs-lms')) )+'</div>'
    body+=heading(t('1. The digest tells the signer where to go','1. 先读摘要：在哪棵树、用哪个叶？'),'slh-trace')
    body+=p(t('Use 128s throughout this example. Key generation derives the public root from the top XMSS tree only (height 9, 512 leaves). SK.seed derives private WOTS+ and FORS values on demand. SK.prf derives the public randomizer R. PK.seed configures the hash operations; PK.root is the value verification must recover.',
              '以下用 128s 贯穿例子。生成密钥只需算顶层 XMSS 树的根（高度 9、512 个叶）。SK.seed 按需派生 WOTS+ 和 FORS 的秘密值；SK.prf 生成随签名公开的随机化值 R；PK.seed 用于带地址的哈希，PK.root 是验签要重建的根。'))
    body+='<div id="depth-slh-digest">'+figures(lang,('slh-digest-route',
        t('Read the digest as data plus a route','摘要的两项任务：提供要签的数据，指定从哪里签'),
        t('For 128s, read 21, 7 and 2 bytes, respectively. Keep the low 54 and 9 bits of the latter two big-endian integers. The 168-bit MD selects one leaf in each of 14 FORS trees; the 63-bit route selects the bottom XMSS tree and the WOTS+ position that authenticates this particular FORS key.',
          '128s 依次读取 21、7、2 字节，后两个大端整数分别只保留低 54 和低 9 位。168 位 MD 在 14 棵 FORS 树中各选一个叶；63 位路径则定位底层 XMSS 的树和 WOTS+ 位置，由该位置为这一套 FORS 公钥签名。')))+'</div>'
    body+=m('R = PRF_msg(SK.prf, opt_rand, M′)\ndigest = H_msg(R, PK.seed, PK.root, M′)')
    body+=p(t('M′ includes the standard’s mode and context encoding. Hedged signing uses additional fresh randomness; deterministic signing sets opt_rand to PK.seed. Key generation still requires secure randomness in both cases. Neither mode needs an incrementing leaf counter.',
              'M′ 包含标准要求的模式与上下文编码。对冲签名（hedged）引入额外的新鲜随机值；确定性签名把 opt_rand 设为 PK.seed。两种模式在生成密钥时都需要安全随机源，签名时则都不需要递增的叶计数器。'))
    body+=heading(t('2. FORS: divide the digest among parallel trees','2. FORS：把摘要分给并列的小树'),'slh-fors')+forest_figure(lang)+range_figure(lang)
    body+=p(t('FORS (Forest of Random Subsets) is a few-time signature made from parallel trees. Each of the 14 trees gets one 12-bit selector j. In tree i the leaf index is i×4,096+j: the local leaf 100 has index 100 in tree 0 but 4,196 in tree 1. For the chosen leaf, send its n-byte secret value and 12 sibling hashes. Verification hashes the secret into a leaf, reconstructs the root in the correct left/right order, and compresses the 14 roots into one 16-byte FORS public key. A FORS leaf has no Winternitz chains underneath it.',
              'FORS（随机子集森林）是一种用并列小树构造的少次签名。14 棵树各读入一个 12 位选择值 j。第 i 棵树的叶索引是 i×4,096+j，所以树 0 的局部叶 100 编为 100，树 1 的同号叶则编为 4,196。对选中的叶，发送其 n 字节秘密原值和 12 个兄弟哈希。验证者把秘密值哈希成叶，按左右顺序复原每棵树根，再把 14 个根压缩成一个 16 字节的 FORS 公钥。FORS 的叶下面没有 Winternitz 链。'))
    body+=disclosure(t('Address and size formulas','展开：节点地址和大小公式'),
        m('leaf index = i·2ᵃ + j\nsibling at height z = i·2^(a−z) + ((j >> z) XOR 1)\nSIG_FORS size = k(a+1)n = 14×13×16 = 2,912 B')+p(t(
          'One forest has 57,344 logical leaves. SK.seed and typed ADRS derive each secret with PRF; a separate addressed hash F produces the leaf. The outer tree and key-pair address also distinguish different forests. The tree number here is not the bottom XMSS index from H_msg.',
          '一套森林有 57,344 个逻辑叶。用 SK.seed 与带类型的 ADRS 经 PRF 派生秘密，再用独立的带地址哈希 F 生成叶。外层的树地址和密钥对地址还能区分不同森林。这里的 FORS 树号不是 H_msg 给出的底层 XMSS 树号。')))
    body+=heading(t('3. WOTS+ and XMSS: connect that forest to the public root','3. WOTS+ 和 XMSS：把这套森林接到公开根'),'slh-hypertree')
    body+=figure(lang,'depth-slh-wots',t('One WOTS+ chain: sign stops at 6; verify continues to 15','一条 WOTS+ 链：签名走到 6，验签补到 15'),
        '<div class="chain-steps" aria-hidden="true">'+''.join(f'<span class="{"before" if j<6 else "released" if j==6 else "after"}">{j}</span>' for j in range(16))+'</div>',
        t('6 hashes from the private start; publish position 6; verify with 9 more. 128s has 32 value chains plus 3 checksum chains. Their endpoints compress to one WOTS+ public key, which is an XMSS leaf. The chain step is address-bound; the checksum supplies positions on separate chains.',
          '从秘密起点算 6 次，把第 6 个值放进签名，验签再算 9 次。128s 有 32 条数据链和 3 条校验和链；全部端点压缩成一个 WOTS+ 公钥，作为 XMSS 叶。每一步都绑定地址；校验和在另外的链上给出要走到的位置。'))
    body+=visual(lang,'depth-slh',t('Read upward: each layer authenticates the value below','从下往上读：每层认证下面交来的值'),[
        ('FORS',t('Authenticate md → recover PK_FORS','认证 md → 恢复 PK_FORS'),''),
        (t('XMSS layer 0','XMSS 第 0 层'),t('WOTS+ signs PK_FORS; its path leads to Root₀','WOTS+ 签 PK_FORS；沿认证路径得到 Root₀'),'accent'),
        (t('XMSS layers 1–5','XMSS 第 1–5 层'),t('Each WOTS+ signs the previous layer’s subtree root','每个 WOTS+ 签低一层子树的根'),''),
        (t('XMSS layer 6','XMSS 第 6 层'),t('Recover the top root and compare with PK.root','重建顶层根，与 PK.root 对照'),'accent')],
        t('One selected XMSS tree and one path per layer, each path 9 nodes long. The layers are linked by signatures, not by hashing child roots as leaves of an ordinary Merkle tree.',
          '每层只走一棵选中的 XMSS 树和一条 9 节点路径。层与层靠签名连接，不是把下层根直接当成普通 Merkle 树的叶来哈希。'))
    body+=p(t('WOTS+ stands for Winternitz One-Time Signature Plus. XMSS is the Merkle-tree layer that authenticates a WOTS+ public key. Here XMSS is an internal component of FIPS 205, not the standalone stateful XMSS format.',
              'WOTS+ 是 Winternitz 一次性签名；XMSS 用 Merkle 树认证 WOTS+ 公钥。在这里，XMSS 是 FIPS 205 的内部组件，不能与独立的有状态 XMSS 格式互换。'))
    body+=p(t('The low 9 bits of the lower tree index select the next layer’s leaf; the remaining bits select that layer’s tree. So a bottom address selects the whole route. There are 2⁵⁴ bottom XMSS trees with 512 positions each, hence 2⁶³ logical FORS forests. KeyGen does not build those forests; it only builds the top XMSS tree.',
              '每上一层，将当前树索引的低 9 位用作新层叶索引，其余位用作新层树索引。因此底层地址决定整条路线。底层有 2⁵⁴ 棵 XMSS 树，每棵 512 个位置，逻辑上有 2⁶³ 套 FORS 森林。生成密钥不建这些森林，只建顶层 XMSS 树。'))
    body+=heading(t('4. If an address repeats, what is signed again?','4. 即使地址重复，重复签的是什么？'),'slh-state')
    body+=p(t('In LMS, reusing a leaf can put two different message digests into the same LM-OTS chains. Avoid it by durably reserving a fresh q before publishing a signature. In SLH-DSA, the bottom position is derived from the digest rather than reserved. Repetition is accounted for by the whole construction; it is not assumed impossible.',
              'LMS 若重复使用某个叶，可能让同一把 LM-OTS 密钥签两个不同的消息摘要。要先持久化预留新的 q，才能对外给出签名。SLH-DSA 不预留位置，而由摘要导出地址；整个构造把地址重复纳入了设计，并不假设它绝不会发生。'))
    body+=table([t('At a repeated address','重返同一地址'),t('What stays fixed or changes?','待认证内容是否变化？')],[
        ('FORS',t('The digest may select other leaves. This few-time component tolerates limited reuse under the full scheme’s security analysis; exposures accumulate.',
                  '摘要可选到不同叶。FORS 是少次签名；在完整构造的安全分析内可容纳有限重复，公开的叶材料会累积。')),
        (t('Bottom WOTS+','底层 WOTS+'),t('Signs the same fixed FORS public key. Leaves revealed by FORS change; the forest’s roots do not.',
                                             '签的是同一个固定 FORS 公钥。FORS 公开哪些叶会变化，但各树的根不变。')),
        (t('Upper WOTS+','上层 WOTS+'),t('Signs the same fixed child XMSS root at that address, not a new user message.',
                                            '同一地址始终签固定的下层 XMSS 根，而不是新的用户消息。'))])
    body+=p(t('Stateless removes cryptographic leaf-allocation state, not key protection, authorization, audit or usage limits. The 12 FIPS 205 Table 2 sets are designed for at most 2⁶⁴ messages per key pair. That is a design bound, not a required counter or permission to reuse a bare FORS or WOTS+ key arbitrarily; profiles can be stricter.',
              '无状态移除的是密码学上的叶分配状态，不是密钥保护、签名授权、审计或使用上限。FIPS 205 表 2 的 12 套参数以每对密钥最多签署 2⁶⁴ 条消息为设计条件；这不是算法要求的计数器，也不允许任意复用裸 FORS 或 WOTS+ 密钥。应用规范还可以更严格。'))
    body+=sizes(lang)+compare(lang)
    from pqc_interfaces import scheme
    body+=disclosure(t('Key objects and KeyGen / Sign / Verify pseudocode','展开：密钥字段与 KeyGen / Sign / Verify 伪代码'),scheme(lang,'slh-dsa'))
    body+='<p class="algorithm-references">'+link('FIPS 205 §4–11 / Algorithms 5–25, Table 2',FIPS)+' · '+link('RFC 8554 §4–6',RFC+'#section-4')+' · '+link('NIST SP 800-208','https://csrc.nist.gov/pubs/sp/800/208/final')+'</p></div>'
    return body

def sizes(lang):
    t,p,m,table=helpers(lang)
    n,h,d,a,k=PARAMS[0][1:6]
    parts=signature_parts(n,h,d,a,k)
    tiles=[
        ('R',t('Public randomizer','公开随机化值'),''),
        ('SIG_FORS',t('14 secrets + 168 siblings','14 个秘密原值＋168 个兄弟节点'),'slh-fors-tone'),
        ('WOTS+',t('7 signatures of 560 B each','7 份，每份 560 字节'),'slh-ht-tone'),
        (t('XMSS paths','XMSS 路径'),t('7 paths of 9 nodes each','7 条路径，每条 9 个节点'),'slh-path-tone')]
    body=heading(t('5. Where the 7,856 bytes go','5. 7,856 字节是怎么加出来的？'),'slh-parameters')
    body+=figure(lang,'depth-slh-bytes',t('128s signature: most bytes are chains and paths','128s 签名：主要空间用来装链值和认证路径'),
        boxes([(f'{name} · {size:,} B',desc,tone) for (name,desc,tone),size in zip(tiles,parts)],'slh-size'),
        t('The last two blocks are grouped here to count bytes. On the wire, SIG_HT interleaves each WOTS+ signature with its own path, in bottom-to-top layer order.',
          '为说明大小，这里把各层的 WOTS+ 签名与路径分别合计。实际编码中，SIG_HT 自底向上排列，每份 WOTS+ 签名后面紧跟本层路径。'))
    body+=m('signature bytes = n[1 + k(a+1) + d·len + h]\n128s: 16 + 2,912 + 3,920 + 1,008 = 7,856 B')
    body+=disclosure(t('Compare all six parameter shapes (SHA2 and SHAKE)','展开：六组参数形状（各有 SHA2 与 SHAKE）'),
        p(t('n is bytes per node/secret, d is the layer count, h is total height, h′=h/d is XMSS height, and k and a are FORS tree count and height.',
            'n 是节点／秘密值的字节数，d 是层数，h 是总高度，h′=h/d 是 XMSS 树高，k 和 a 分别是 FORS 树数和树高。'))+
        table([t('Set','参数组'),'n','h / d / h′','k / a','WOTS+ len',t('NIST category','NIST 安全类别'),t('PK / SK (B)','公钥／私钥 (B)'),t('Signature (B)','签名 (B)')],
        [(name,str(n),f'{h} / {d} / {h//d}',f'{k} / {a}',str(wots_len(n)),str(c),f'{2*n} / {4*n}',f'{sum(signature_parts(n,h,d,a,k)):,}') for name,n,h,d,a,k,c in PARAMS]))
    body+=p(t('Why is 128f faster to sign but larger? Its 22 selected XMSS trees have height 3 (8 leaves each), versus 7 trees of height 9 (512 leaves each) for 128s. A full-subtree illustration gives 176 versus 3,584 WOTS+ leaf positions. The FORS trees are also shallower. But 22 layers must carry 22 WOTS+ signatures. These are structural counts, not latency measurements or exact hash counts.',
              '为什么 128f 签名更快、签名值反而更大？128f 要走 22 层，但选中的每棵 XMSS 树高度只有 3、共 8 个叶；128s 只走 7 层，每棵却有 512 个叶。按整棵子树规模比较，是 176 个与 3,584 个 WOTS+ 叶位置。128f 的 FORS 树也更浅，但 22 层就要带 22 份 WOTS+ 签名。这里比较的是结构规模，不是实测耗时或精确的哈希调用次数。'))
    body+=figures(lang,('slh-toy-leaves',
        t('Eight leaves in one height-3 tree','一棵高 3 的树有八个叶子'),
        t('Depth 3 means three siblings in an authentication path. This sketch fits one XMSS tree of 128f, not a FORS tree or the entire hypertree.',
          '高 3 意味着认证路径有 3 个兄弟节点。这张图只对应 128f 的一棵 XMSS 树，不是 FORS 树或整棵超树。')))
    return body

def compare(lang):
    t,p,m,table=helpers(lang)
    body=heading(t('6. SLH-DSA and LMS: same hash-tree idea, different responsibility','6. SLH-DSA 与 LMS：都用哈希树，谁来保证签名位置安全？'),'slh-vs-lms')
    body+=table([t('Compare','比较项'),'LMS','SLH-DSA'],[
        (t('What signs the user message?','谁签用户消息？'),
         t('One LM-OTS key signs a randomized message digest.','一把 LM-OTS 密钥签随机化后的消息摘要。'),
         t('FORS signs md; WOTS+ authenticates the fixed forest public key and child roots.','FORS 签 md；WOTS+ 认证固定的森林公钥与各层子树根。')),
        (t('How is a location chosen?','怎样选位置？'),
         t('Durably reserve q. Prevent duplicate allocation under rollback, crash and concurrent signing.','持久化预留 q；回滚、崩溃、并发时都不能重复分配。'),
         t('Derive the position from H_msg; no per-signature leaf allocator. Still protect seeds and enforce policy.','由 H_msg 导出位置，不需要逐签名的叶分配器；仍须保护种子并执行使用策略。')),
        (t('Which proofs travel?','携带哪些证明？'),
         t('Single tree: q, LM-OTS signature and one path, plus types. HSS adds signatures authenticating child LMS keys.','单树：q、LM-OTS 签名、一路认证路径与类型字段。HSS 再附上级对下级 LMS 公钥的签名。'),
         t('R, a FORS opening from each tree and a WOTS+ signature plus path per XMSS layer.','R、每棵 FORS 树的开叶材料，以及每层 XMSS 的 WOTS+ 签名与路径。')),
        (t('Example wire size','示例签名大小'),
         t('SHA256 M32 H20 + N32 W4: 2,828 B; with W8: 1,772 B. Not HSS.','SHA256 M32 H20＋N32 W4：2,828 B；换 W8：1,772 B。不含 HSS。'),
         t('7,856 B for 128s; 17,088 B for 128f. These examples compare wire sizes, not equal security claims.','128s：7,856 B；128f：17,088 B。只比较这些配置的字节数，不主张安全性等价。')),
        (t('Work after key generation','生成密钥后的工作量'),
         t('With cached tree nodes the signer computes one LM-OTS signature and reads a path.','缓存树节点后，签名端主要算一份 LM-OTS 签名，再读取路径。'),
         t('The signer may need to generate many fresh subtree nodes. A verifier works from supplied paths; it does not regenerate whole subtrees.','签名可能需要现算大量子树节点；验签只沿已提供的路径复算，不重建整棵子树。'))])
    body+=p(t('Where state cannot be coordinated reliably across replicas, stateless signing removes a specific failure mode. Where signing is centralized and a secure device can guarantee single use, LMS can be attractive for small signatures. Benchmark the actual profile, platform and cache policy; neither scheme has a universal timing ratio.',
              '如果副本之间很难可靠协调状态，无状态签名消除了叶索引重复分配这一故障模式；如果签名集中，设备能保证索引只用一次，LMS 较短的签名有吸引力。耗时要按所选配置、平台和缓存策略实测，没有通用的倍数。'))
    body+=disclosure(t('Why full precomputation differs','展开：为什么不能像 LMS 一样缓存整套链？'),
        m('LMS H20 / W4: 2²⁰ × 67 × 16 × 32 B = 33.5 GiB\nSLH-DSA-128s bottom WOTS+ only: 2⁶³ × 35 × 16 × 16 B = 70 ZiB')+
        p(t('These estimates include every chain position, including secret starts, and omit storage overhead, tree nodes and FORS. Full SLH-DSA precomputation is impractical; bounded reuse of upper-layer public nodes or authenticated subtrees is a different optimization. Any cache containing secret chain material must be protected like a signing key.',
            '这里只算各链的所有位置（含秘密起点），不计存储开销、树节点和 FORS。全量预计算 SLH-DSA 不现实；按需缓存上层公开节点或子树是另一种优化。缓存若含秘密链值，必须像签名私钥一样保护。')))
    body+='<p class="algorithm-references">'+link(t('LMS walkthrough','LMS 签名与验签详解'),'#lms-walkthrough')+' · '+link(t('LMS timing and cache costs','LMS 耗时与缓存细节'),'#lms-cost')+'</p>'
    return body
