export const environment = {
  apiBaseUrl: 'https://aguilarmunoz.infinityfree.me/api',
  // Clave PUBLICA VAPID de los avisos push (la privada vive solo en el .env de
  // la VM y del PC). Es publica por diseno: identifica a quien envia.
  vapidPublica: 'BCS9_hdrxNSozLVBuyaFF7B-BXYDxL4D4bNgVPtPWSYNU8XBxZyWnuw0HzXEK-wxw611rA5b2G17YCier15jfdc',
  apiToken: 'GymTracker2026_SecureToken_xyz',
  // API PUBLICA del modo demo (dashboard de la VM): solo datos simulados
  demoApi: 'https://20-150-209-104.sslip.io/demo/api',
  // en la copia de otra persona las dos apps viven en el mismo sitio y se enlazan ('nutri/' y '../')
  otraApp: ''
};
