<script setup>
  // Décor plein écran en papier découpé : chaque plan est un SVG empilé,
  // décalé en parallaxe selon le doigt, la souris ou l'inclinaison du téléphone.
  import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
  import layers from './scene.js'

  const root = ref(null)

  // Téléphone : scène en hauteur, calée en haut (la carte occupe le bas).
  // Grand écran : scène carrée, comme l'icône, dans un cadre.
  const PORTRAIT = 'viewBox="0 0 1024 2048" preserveAspectRatio="xMidYMin slice"'
  const wide = ref(false)
  const mq = window.matchMedia?.('(min-width: 900px)')
  const onMq = () => { wide.value = !!mq?.matches }
  onMq()
  const svgs = computed(() => layers.map((l) => ({
    depth: l.depth,
    svg: wide.value
      ? l.svg.replace(PORTRAIT, 'viewBox="0 0 1024 1024" preserveAspectRatio="xMidYMid slice"')
      : l.svg.replace(PORTRAIT, 'viewBox="0 130 1024 2048" preserveAspectRatio="xMidYMin slice"'),
  })))
  let target = { x: 0, y: 0 }
  let current = { x: 0, y: 0 }
  let raf = 0

  const reduceMotion = () => window.matchMedia?.('(prefers-reduced-motion: reduce)').matches

  const setTarget = (x, y) => {
    target = { x: Math.max(-1, Math.min(1, x)), y: Math.max(-1, Math.min(1, y)) }
  }
  const onPointer = (e) => setTarget((e.clientX / window.innerWidth) * 2 - 1, (e.clientY / window.innerHeight) * 2 - 1)
  const onTilt = (e) => {
    if (e.gamma == null || e.beta == null) return
    setTarget(e.gamma / 25, (e.beta - 45) / 25)
  }

  const tick = () => {
    current.x += (target.x - current.x) * 0.06
    current.y += (target.y - current.y) * 0.06
    root.value?.style.setProperty('--px', current.x.toFixed(4))
    root.value?.style.setProperty('--py', current.y.toFixed(4))
    raf = requestAnimationFrame(tick)
  }

  onMounted(() => {
    mq?.addEventListener('change', onMq)
    if (reduceMotion()) return
    window.addEventListener('pointermove', onPointer, { passive: true })
    window.addEventListener('deviceorientation', onTilt, { passive: true })
    raf = requestAnimationFrame(tick)
  })

  onBeforeUnmount(() => {
    mq?.removeEventListener('change', onMq)
    cancelAnimationFrame(raf)
    window.removeEventListener('pointermove', onPointer)
    window.removeEventListener('deviceorientation', onTilt)
  })
</script>

<template>
  <div ref="root" class="papercut" aria-hidden="true">
    <div class="papercut__frame">
      <div v-for="(layer, i) in svgs" :key="i" class="papercut__layer" :style="{ '--d': layer.depth }"
        v-html="layer.svg"></div>
    </div>
  </div>
</template>
