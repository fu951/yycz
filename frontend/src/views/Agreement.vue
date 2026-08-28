<script setup lang="ts">
/** 用户协议（游客端公开页面） */
import { useRouter } from 'vue-router'

const router = useRouter()
</script>

<template>
  <div class="doc">
    <header class="glass-nav doc__nav">
      <button class="doc__back" @click="router.back()">‹</button>
      <span class="doc__nav-title">用户协议</span>
      <span class="doc__nav-spacer"></span>
    </header>

    <article class="glass-card doc__body">
      <h1 class="doc__title">游愿 · 用户协议</h1>
      <p class="doc__meta">版本：V1.0　更新日期：2026-08-17　生效日期：2026-08-17</p>

      <p class="doc__lead">
        欢迎使用「游愿」智慧文旅共识平台（以下简称“本平台”）。本平台由运营方提供文旅信息、社区讨论、用户互动、共创想法、项目展示与票务服务。在注册、登录或使用本平台任何服务前，请仔细阅读并充分理解本协议的全部内容，特别是以粗体标识的条款。您勾选同意、注册、登录或以其他方式使用本平台服务，即视为您已阅读并同意受本协议约束。
      </p>

      <h2>一、定义</h2>
      <p>1.1 本平台：指“游愿”移动端（H5）应用及其网页端、后续延伸产品，包括社区、联系人、共创、票务等功能模块。</p>
      <p>1.2 用户：指注册并使用本平台的自然人，包括游客、景区、创作者、运营方及平台管理员等角色。</p>
      <p>1.3 服务：指本平台向用户提供的各项功能，包括但不限于社区讨论、好友聊天、实名认证、想法共创、项目展示、场次购票、电子凭证、体验评价、发票申请等。</p>

      <h2>二、账号注册与使用</h2>
      <p>2.1 您应使用本人真实有效的手机号码注册账号，并妥善保管账号信息与验证码。凡通过您的手机号及验证码进行的操作，均视为您本人的行为，您应对其承担相应责任。</p>
      <p>2.2 一个手机号仅可注册一个账号。您注册时填写的昵称、头像等信息不得违反法律法规或公序良俗，不得冒用他人身份。</p>
      <p>2.3 <b>实名认证：</b>依据《中华人民共和国居民身份证法》《未成年人保护法》及文旅行业实名制管理要求，本平台在您购票、报名活动或进行其他依法需要核验身份的场景下，将要求您完成实名认证。您提交的真实姓名与身份证号码仅用于票证登记、核销与合规审核。</p>
      <p>2.4 如您的账号存在异常登录、被盗用等风险，请立即联系平台客服处理。因您未妥善保管账号信息导致的损失，由您自行承担。</p>

      <h2>三、服务内容与使用规范</h2>
      <p>3.1 社区讨论：您可以在社区发布、评论、点赞、回复讨论内容。您发布的帖子、评论应当真实、合法，不得包含违法信息或侵犯他人合法权益的内容。</p>
      <p>3.2 联系人：您可以通过手机号或昵称搜索其他用户并添加好友、进行私聊。请勿向他人发送骚扰、辱骂、广告营销、诈骗等不当信息。</p>
      <p>3.3 想法共创：您可以发布“我想玩”等共创想法，并对他人想法进行支持、收藏、意向预约等操作。共创想法需经平台审核通过后公开展示。</p>
      <p>3.4 购票与电子凭证：您可以购买已正式运营项目的场次门票。购票前须完成实名认证；支付成功后生成电子凭证，入场时向工作人员出示核销码完成核销。</p>
      <p>3.5 您承诺不利用本平台从事下列行为：发布危害国家安全、破坏民族团结、宣扬恐怖主义等违法违规内容；侵害他人名誉权、隐私权、知识产权等合法权益；发布虚假、诈骗信息；从事任何形式的网络攻击、爬取、批量注册等行为；其他违反法律法规或本协议约定的行为。</p>
      <p>3.6 平台有权对违反上述规范的内容进行删除、屏蔽，并视情节对相关账号采取警告、限制功能、封禁等处理措施；涉嫌违法犯罪的，平台将依法向有关部门报告。</p>

      <h2>四、知识产权</h2>
      <p>4.1 您在平台发布的原创内容，其著作权归您所有。您授予平台及其运营方在全球范围内、非独占、可再许可的信息网络传播权，以便平台展示、传播该等内容。</p>
      <p>4.2 平台自身的商标、页面设计、软件、文档等知识产权归平台或相应权利人所有，未经许可，任何用户不得擅自使用。</p>

      <h2>五、交易与票务</h2>
      <p>5.1 场次库存、价格以页面展示为准。订单创建后请在约定时间内完成支付，逾期未支付可能被取消。</p>
      <p>5.2 电子凭证一人一码，仅限本人或订单内登记的实名持有人使用，请勿转借、泄露核销码。</p>
      <p>5.3 退款政策以项目页“退款说明”为准。已核销凭证不可退款；未核销且符合退款条件的订单，可联系平台申请退款。</p>
      <p>5.4 如需发票，可在订单详情页申请电子发票，开票信息以您提交的内容为准。</p>

      <h2>六、费用</h2>
      <p>6.1 目前本平台的基础信息服务（社区、聊天、共创）免费提供，平台后续如有收费项目将另行公示。</p>
      <p>6.2 票款等交易费用通过持牌支付渠道收取，具体以支付页面展示为准。</p>

      <h2>七、未成年人保护</h2>
      <p>7.1 未满 14 周岁的未成年人不得注册使用本平台；已满 14 周岁未满 18 周岁的未成年人应在监护人指导下使用。</p>
      <p>7.2 未成年用户参与购票、活动须由监护人陪同或经监护人同意，本平台不向未成年人销售不适宜的产品。</p>

      <h2>八、免责声明</h2>
      <p>8.1 平台上的景区信息、项目方案、用户评价等内容由景区、创作者或用户提供，平台已尽审核义务，但不对其真实性、准确性、完整性作绝对保证。</p>
      <p>8.2 因不可抗力、网络故障、设备故障等不可归责于平台的原因导致服务中断或数据丢失的，平台在法律允许范围内不承担责任，但将尽力恢复。</p>

      <h2>九、协议的变更与终止</h2>
      <p>9.1 平台有权根据业务发展需要修改本协议，修改后的协议将在页面公示；重大变更将另行通知。您继续使用服务即视为接受修改后的协议。</p>
      <p>9.2 如您违反本协议或相关法律法规，平台有权中止或终止向您提供服务，并保留追究法律责任的权利。</p>

      <h2>十、法律适用与争议解决</h2>
      <p>10.1 本协议的订立、效力、解释、履行及争议解决均适用中华人民共和国法律。</p>
      <p>10.2 因本协议产生的争议，双方应友好协商解决；协商不成的，任何一方可向平台运营方所在地有管辖权的人民法院提起诉讼。</p>

      <h2>十一、联系我们</h2>
      <p>如您对本协议有任何疑问、意见或建议，可通过平台「消息中心」联系客服，或向平台运营方发送邮件。</p>

      <p class="doc__footer">感谢您使用「游愿」，愿每一个心愿，都能变成可体验的旅程。</p>
    </article>

    <div class="doc__spacer"></div>
  </div>
</template>

<style scoped>
.doc { display: flex; flex-direction: column; gap: var(--space-4); padding-bottom: var(--space-8); }
.doc__nav {
  position: sticky; top: 0; z-index: 50;
  display: flex; align-items: center;
  min-height: var(--nav-height);
  padding: env(safe-area-inset-top) var(--space-4) 0;
  gap: var(--space-3);
}
.doc__back {
  background: none; border: none;
  font-size: 28px; line-height: 1;
  color: var(--color-text);
  cursor: pointer;
  width: 32px; height: 32px;
  display: flex; align-items: center; justify-content: center;
}
.doc__nav-title { font-size: var(--text-md); font-weight: var(--font-weight-semibold); }
.doc__nav-spacer { flex: 1; }

.doc__body { padding: var(--space-6); }
.doc__title { font-size: var(--text-xl); font-weight: 700; text-align: center; }
.doc__meta { font-size: var(--text-xs); color: var(--color-text-secondary); text-align: center; margin: var(--space-2) 0 var(--space-4); }
.doc__lead { font-size: var(--text-sm); color: var(--color-text-secondary); line-height: 1.8; }
.doc__body h2 { font-size: var(--text-md); font-weight: 700; margin: var(--space-5) 0 var(--space-2); color: var(--color-primary); }
.doc__body p { font-size: var(--text-sm); line-height: 1.8; color: var(--color-text); margin-bottom: var(--space-2); }
.doc__footer { text-align: center; color: var(--color-text-secondary); margin-top: var(--space-5); font-size: var(--text-xs); }
.doc__spacer { height: var(--space-4); }
</style>