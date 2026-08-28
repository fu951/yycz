import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import GlassModal from '../GlassModal.vue'

// GlassModal 使用 <Teleport to="body">，在 jsdom 中需 stub 才能在 wrapper 内查询到内容
const mountModal = (props: Record<string, unknown> = {}, opts: Record<string, unknown> = {}) =>
  mount(GlassModal as never, {
    props: { visible: true, title: '测试标题', ...props } as never,
    global: { stubs: { Teleport: true } },
    ...(opts as object),
  } as never)

describe('GlassModal', () => {
  it('renders correctly when visible', () => {
    const wrapper = mountModal()
    expect(wrapper.find('.glass-modal-mask').exists()).toBe(true)
    expect(wrapper.find('.glass-modal__title').text()).toBe('测试标题')
  })

  it('does not render when not visible', () => {
    const wrapper = mountModal({ visible: false })
    expect(wrapper.find('.glass-modal-mask').exists()).toBe(false)
  })

  it('emits close event when close button is clicked', async () => {
    const wrapper = mountModal({ closable: true })
    await wrapper.find('.glass-modal__close').trigger('click')
    expect(wrapper.emitted('close')).toBeTruthy()
  })

  it('emits close event when mask is clicked', async () => {
    const wrapper = mountModal({ maskClosable: true })
    await wrapper.find('.glass-modal-mask').trigger('click')
    expect(wrapper.emitted('close')).toBeTruthy()
  })

  it('does not emit close event when mask is clicked and maskClosable is false', async () => {
    const wrapper = mountModal({ maskClosable: false })
    await wrapper.find('.glass-modal-mask').trigger('click')
    expect(wrapper.emitted('close')).toBeFalsy()
  })

  it('renders slot content', () => {
    const wrapper = mount(GlassModal as never, {
      props: { visible: true, title: '测试标题' } as never,
      slots: { default: '<p class="slot-content">测试内容</p>' },
      global: { stubs: { Teleport: true } },
    } as never)
    expect(wrapper.find('.slot-content').exists()).toBe(true)
    expect(wrapper.find('.slot-content').text()).toBe('测试内容')
  })

  it('renders footer when footer prop is true', () => {
    const wrapper = mountModal({ footer: true })
    expect(wrapper.find('.glass-modal__footer').exists()).toBe(true)
  })

  it('does not render footer when footer prop is false', () => {
    const wrapper = mountModal({ footer: false })
    expect(wrapper.find('.glass-modal__footer').exists()).toBe(false)
  })

  it('emits ok event when confirm button is clicked', async () => {
    const wrapper = mountModal({ footer: true })
    await wrapper.find('.glass-btn--primary').trigger('click')
    expect(wrapper.emitted('ok')).toBeTruthy()
  })

  it('emits cancel and close events when cancel button is clicked', async () => {
    const wrapper = mountModal({ footer: true })
    await wrapper.find('.glass-btn--cancel').trigger('click')
    expect(wrapper.emitted('cancel')).toBeTruthy()
    expect(wrapper.emitted('close')).toBeTruthy()
  })

  it('applies correct size class', () => {
    const wrapper = mountModal({ size: 'large' })
    expect(wrapper.find('.glass-modal--large').exists()).toBe(true)
  })

  it('applies custom width', () => {
    const wrapper = mountModal({ width: '800px' })
    const modal = wrapper.find('.glass-modal')
    expect(modal.attributes('style')).toContain('max-width: 800px')
  })
})
