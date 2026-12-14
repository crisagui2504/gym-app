// El despertador del motor: cada hora le pide a GitHub que corra la tarea "auto"
// (.github/workflows/motor-nube.yml). Vive en Google Apps Script, en el proyecto
// "Reloj GymTracker"; esta es la copia.
//
// Por que: los horarios de GitHub Actions llegan horas tarde o no llegan; una
// corrida pedida por la API arranca al momento. Ver docs/MOTOR_EN_LA_NUBE.md.
//
// El token NO va aqui: vive en Configuracion del proyecto > Propiedades de la
// secuencia de comandos, con el nombre GITHUB_TOKEN. Es un token fino de GitHub
// que solo puede lanzar corridas de este repo (Actions: Read and write).
// Activador: pedirMotor, por tiempo, cada hora.
const URL_FLUJO = 'https://api.github.com/repos/crisagui2504/gym-app/actions/workflows/motor-nube.yml/dispatches';

function pedirMotor() {
  const token = PropertiesService.getScriptProperties().getProperty('GITHUB_TOKEN');
  if (!token) throw new Error('Falta la propiedad GITHUB_TOKEN');
  const r = UrlFetchApp.fetch(URL_FLUJO, {
    method: 'post',
    contentType: 'application/json',
    headers: {
      Authorization: 'Bearer ' + token.trim(),
      Accept: 'application/vnd.github+json'
    },
    payload: JSON.stringify({ ref: 'main', inputs: { tarea: 'auto' } }),
    muteHttpExceptions: true
  });
  const codigo = r.getResponseCode();
  // 401/403: el token vencio o no tiene permiso. El error llega por correo de Google.
  if (codigo < 200 || codigo >= 300) throw new Error('GitHub respondio ' + codigo);
  console.log('Motor pedido a GitHub (' + codigo + ')');
}
