/** Lo que dice el servidor + lo que este telefono marco y aun no manda (id -> alta o baja). */
export function conPendientes(servidor: string[], pendientes: Record<string, boolean>): string[] {
  const juntos = new Set(servidor);
  for (const [id, alta] of Object.entries(pendientes)) {
    if (alta) juntos.add(id);
    else juntos.delete(id);
  }
  return [...juntos];
}
