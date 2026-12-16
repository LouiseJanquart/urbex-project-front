<script setup>
  import PapercutBackdrop from '@/components/papercut/PapercutBackdrop.vue'
  import { useUsersStore } from '@/stores/users'
  import { onMounted, ref } from 'vue'
  import {
    isPasskeyAvailable,
    isPasskeyCancel,
    registerPasskey,
    PASSKEY_ENABLED_KEY,
    PASSKEY_DECLINED_KEY,
  } from '@/services/passkeys'

  const storeUsers = useUsersStore()

  const email = ref('')
  const password = ref('')
  const showPassword = ref(false)
  const passkeyAvailable = ref(false)
  const passkeyBusy = ref(false)
  const passkeyError = ref('')
  // Après une connexion par mot de passe : proposer d'activer Face ID / Touch ID
  const offerPasskey = ref(false)

  onMounted(async () => {
    passkeyAvailable.value = await isPasskeyAvailable()
  })

  const togglePassword = () => { showPassword.value = !showPassword.value }

  const loginUser = async () => {
    if (!email.value || !password.value) { alert('Veuillez remplir tous les champs !'); return }
    const ok = await storeUsers.loginUser(email.value, password.value, { redirect: false })
    if (!ok) return
    const alreadyChosen = localStorage.getItem(PASSKEY_ENABLED_KEY) || localStorage.getItem(PASSKEY_DECLINED_KEY)
    if (passkeyAvailable.value && !alreadyChosen) offerPasskey.value = true
    else storeUsers.goAfterLogin()
  }

  const loginWithPasskey = async () => {
    passkeyError.value = ''
    passkeyBusy.value = true
    try {
      await storeUsers.loginUserWithPasskey()
    } catch (e) {
      if (!isPasskeyCancel(e)) {
        passkeyError.value = e?.status === 401
          ? "Face ID / Touch ID n'est pas encore activé pour ce compte. Connecte-toi une fois avec ton mot de passe."
          : 'Connexion impossible. Réessaie ou utilise ton mot de passe.'
      }
    } finally {
      passkeyBusy.value = false
    }
  }

  const enablePasskey = async () => {
    passkeyError.value = ''
    passkeyBusy.value = true
    try {
      await registerPasskey()
      storeUsers.goAfterLogin()
    } catch (e) {
      if (!isPasskeyCancel(e)) passkeyError.value = "Activation impossible. Tu pourras réessayer depuis ton profil."
    } finally {
      passkeyBusy.value = false
    }
  }

  const skipPasskey = () => {
    localStorage.setItem(PASSKEY_DECLINED_KEY, '1')
    storeUsers.goAfterLogin()
  }

  const goToRegister = () => {
    storeUsers.SwitchPage('register')
  }
</script>

<template>
  <PapercutBackdrop />
  <div class="login_form_wrapper">

    <div v-if="offerPasskey" class="login_form">
      <p class="auth_kicker">Urbex</p>
      <h2 class="login_form__greeting">Connexion express</h2>
      <p class="login_form__passkey_text">
        Activer Face ID / Touch ID sur cet appareil ? Tu resteras connecté un an, et si tu te déconnectes,
        un regard ou ton doigt suffira pour revenir.
      </p>
      <button type="button" class="login_form__submit" :disabled="passkeyBusy" @click="enablePasskey">
        Activer Face ID / Touch ID
      </button>
      <p v-if="passkeyError" class="login_form__passkey_error">{{ passkeyError }}</p>
      <a class="login_form__switch_page" @click.prevent="skipPasskey">Plus tard</a>
    </div>

    <form v-else class="login_form" id="loginForm" @submit.prevent="loginUser">
      <p class="auth_kicker">Urbex</p>
      <h2 class="login_form__greeting">Bon retour, explorateur !</h2>
      <template v-if="passkeyAvailable">
        <button type="button" class="login_form__submit login_form__passkey" :disabled="passkeyBusy"
          @click="loginWithPasskey">
          <span class="material-symbols-outlined">fingerprint</span>
          Face ID / Touch ID
        </button>
        <p v-if="passkeyError" class="login_form__passkey_error">{{ passkeyError }}</p>
        <div class="login_form__separator">ou avec ton mot de passe</div>
      </template>
      <div class="login_form__group">
        <input class="login_form__input" type="email" v-model="email" placeholder="Adresse e-mail"
          autocomplete="username" required />
      </div>
      <div class="login_form__group login_form__group--password">
        <input class="login_form__input" :type="showPassword ? 'text' : 'password'" v-model="password"
          placeholder="Mot de passe" autocomplete="current-password" required />
        <button type="button" class="login_form__toggle_eye" @click.prevent="togglePassword"
          aria-label="Afficher ou masquer le mot de passe">
          <span class="material-symbols-outlined">{{ showPassword ? 'visibility_off' : 'visibility' }}</span>
        </button>
      </div>
      <button type="submit" class="login_form__submit">Se connecter</button>
      <div class="login_form__forgot_pass">Mot de passe oublié ?</div>
      <a class="login_form__switch_page" @click.prevent="goToRegister">Vous n'avez pas de compte ?</a>
      <div class="social_login hidden">
        <div class="social_login__button">Google</div>
        <div class="social_login__button">Facebook</div>
        <div class="social_login__button">Twitter</div>
      </div>
    </form>
  </div>
</template>

<style scoped lang="scss"></style>
