<script setup lang="ts">
/** 隐私政策（游客端公开页面） */
import { useRouter } from 'vue-router'

const router = useRouter()
</script>

<template>
  <div class="doc">
    <header class="glass-nav doc__nav">
      <button class="doc__back" @click="router.back()">‹</button>
      <span class="doc__nav-title">隐私政策</span>
      <span class="doc__nav-spacer"></span>
    </header>

    <article class="glass-card doc__body">
      <h1 class="doc__title">游愿 · 隐私政策</h1>
      <p class="doc__meta">版本：V1.0　更新日期：2026-08-17　生效日期：2026-08-17</p>

      <p class="doc__lead">
        本隐私政策说明「游愿」智慧文旅共识平台（以下简称“本平台”）如何收集、使用、存储、共享和保护您的个人信息。我们深知个人信息对您的重要性，将按照《中华人民共和国个人信息保护法》《中华人民共和国网络安全法》等法律法规的要求处理您的个人信息。请您在使用本平台服务前仔细阅读并理解本政策。
      </p>

      <h2>一、我们收集的信息</h2>
      <p><b>1.1 注册与账号信息：</b>您在注册、登录时提供的手机号码、昵称、头像等信息。</p>
      <p><b>1.2 实名认证信息：</b>您在实名认证时提供的真实姓名、身份证号码。依据文旅行业实名制要求，此类信息属于敏感个人信息，我们仅在购票、报名等法定场景收集，并采取加密存储等保护措施。</p>
      <p><b>1.3 内容信息：</b>您在社区发布的帖子、评论、图片，您发送的聊天消息（含图片），以及您发布的共创想法等。</p>
      <p><b>1.4 交易信息：</b>您购票时产生的订单信息、场次信息、电子凭证、发票信息、体验评价等。</p>
      <p><b>1.5 设备与日志信息：</b>为保障服务安全与排查故障，我们可能收集设备型号、操作系统、浏览器类型、IP 地址、访问时间与页面记录等日志信息。</p>

      <h2>二、我们如何使用信息</h2>
      <p>2.1 提供与维护服务：用于账号登录、实名核验、社区展示、好友聊天、购票出票、凭证核销、发票开具、评价展示等核心功能。</p>
      <p>2.2 安全保障与合规：用于身份核验、风险识别、内容审核、投诉处理以及履行法律法规要求的义务。</p>
      <p>2.3 服务通知：通过站内消息向您发送订单状态、审核结果、系统通知等与服务相关的必要信息。</p>
      <p>2.4 统计分析：在去标识化的前提下，用于改进产品体验、进行文旅行业分析。</p>

      <h2>三、信息的共享与公开</h2>
      <p>3.1 我们不会向任何第三方出售您的个人信息。</p>
      <p>3.2 为实现服务所必需，我们可能在以下情形共享您的信息：</p>
      <p>　· 向景区、运营方等主体提供完成票务、核销所必需的订单信息（如姓名、核销码）；</p>
      <p>　· 向持牌支付机构提供完成支付所必需的订单信息；</p>
      <p>　· 在您授权或依法需要时，向政府监管、司法机关提供。</p>
      <p>3.3 您在社区公开发布的内容（如帖子、评论、昵称、头像）将对其他用户可见，请谨慎发布含个人信息的敏感内容。聊天消息仅聊天双方可见。</p>
      <p>3.4 我们对外展示评价、统计等数据时将进行去标识化处理，不会展示您的手机号、身份证号等敏感信息。</p>

      <h2>四、信息的存储与保护</h2>
      <p>4.1 您的个人信息存储于中华人民共和国境内。</p>
      <p>4.2 我们采用加密传输（HTTPS）、数据库访问控制、敏感字段加密存储、脱敏展示（如身份证号仅展示前后段）等技术与管理措施保护您的信息安全。</p>
      <p>4.3 我们仅在实现处理目的所必需的期限内保留您的个人信息。超出期限或您提出删除请求后，我们将依法删除或匿名化处理，法律法规另有规定的除外。</p>

      <h2>五、您的权利</h2>
      <p>5.1 查询与更正：您可在「我的」页面查看并更正您的昵称、头像等资料。</p>
      <p>5.2 删除：您可删除自己发布的内容；对于依法应删除的个人信息，您可联系我们协助处理。</p>
      <p>5.3 撤回同意：您可通过关闭相关功能或联系我们撤回对个人信息处理的授权，撤回不影响撤回前已进行的处理。</p>
      <p>5.4 注销账号：您可联系我们申请注销账号。注销后我们将依法删除或匿名化处理您的个人信息。</p>
      <p>5.5 投诉与举报：如您认为我们侵犯了您的个人信息权益，可向平台客服投诉，或向网信、市场监管等监管部门举报。</p>

      <h2>六、Cookie 与技术标识</h2>
      <p>为保障登录状态与功能正常，我们使用本地存储等技术保存您的登录令牌。我们不会使用 Cookie 进行跨站追踪广告。</p>

      <h2>七、未成年人保护</h2>
      <p>我们非常重视未成年人个人信息保护。未满 14 周岁的儿童不得注册使用本平台；若监护人发现未成年人未经同意向我们提供了个人信息，请及时联系我们删除。</p>

      <h2>八、政策更新</h2>
      <p>我们可能适时修订本政策。重大变更将通过页面公示或消息通知的方式告知您。修订后的政策自公示之日起生效，您继续使用服务即视为接受。</p>

      <h2>九、联系我们</h2>
      <p>如您对本隐私政策有任何疑问、意见或投诉，请通过平台「消息中心」联系客服，或发送邮件至平台运营方。我们将在 15 个工作日内予以回复。</p>

      <p class="doc__footer">您的信任与托付，是我们守护个人信息的第一原则。</p>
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