// Face ID / Touch ID (passkeys WebAuthn) côté navigateur
import {
  browserSupportsWebAuthn,
  platformAuthenticatorIsAvailable,
  startAuthentication,
  startRegistration,
} from '@simplewebauthn/browser'
import { apiFetch } from './http'

// Clés gardées même après une déconnexion (voir logout dans le store)
export const PASSKEY_ENABLED_KEY = 'passkeyEnabled'
export const PASSKEY_DECLINED_KEY = 'passkeyDeclined'

// Vrai si l'appareil a un capteur intégré (Face ID, Touch ID, empreinte, Windows Hello...)
export const isPasskeyAvailable = async () => {
  if (!browserSupportsWebAuthn()) return false
  try {
    return await platformAuthenticatorIsAvailable()
  } catch {
    return false
  }
}

export const deviceLabel = () => {
  const ua = navigator.userAgent || ''
  if (/iPhone/.test(ua)) return 'iPhone'
  if (/iPad/.test(ua)) return 'iPad'
  if (/Macintosh/.test(ua)) return 'Mac'
  if (/Android/.test(ua)) return 'Android'
  if (/Windows/.test(ua)) return 'Windows'
  return 'Appareil'
}

// Enregistre la passkey de cet appareil pour le joueur connecté
export const registerPasskey = async () => {
  const optionsJSON = await apiFetch('/passkeys/register/options', { method: 'POST', auth: true })
  const response = await startRegistration({ optionsJSON })
  await apiFetch('/passkeys/register/verify', {
    method: 'POST',
    auth: true,
    body: { response, label: deviceLabel() },
  })
  localStorage.setItem(PASSKEY_ENABLED_KEY, '1')
  localStorage.removeItem(PASSKEY_DECLINED_KEY)
}

// Connexion d'un geste : renvoie { token, id, username_user, mail_user, role_user }
export const loginWithPasskey = async () => {
  const optionsJSON = await apiFetch('/passkeys/login/options', { method: 'POST' })
  const response = await startAuthentication({ optionsJSON })
  return apiFetch('/passkeys/login/verify', { method: 'POST', body: { response } })
}

// L'utilisateur a fermé la fenêtre Face ID / Touch ID : pas une vraie erreur
export const isPasskeyCancel = (e) => e?.name === 'NotAllowedError' || e?.name === 'AbortError'
