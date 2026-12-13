# Validaciones y reglas de negocio — S02 Tesorería y S03 Barra

Autor: Carlos Carneros Canales.

- **Validaciones**: métodos `@api.constrains` que lanzan `models.ValidationError`, más las `_sql_constraints` de unicidad.
- **Reglas de negocio**: lógica que usa la capa ORM: campos calculados (`@api.depends` + `mapped`/`filtered`), botones de acción, sobrescrituras de `create`/`write`/`unlink`, búsquedas con `self.env[...]`/`search`/`search_count`/`browse`, y `@api.onchange` que corrigen el formulario con `self.update({...})`.

## S02 Tesorería

### Movimiento (`upoferia.movimiento`)
| Validaciones | Reglas de negocio |
|---|---|
| Referencia no vacía | Referencia automática `MOV-AAAA-NNN` (`search_count`) |
| Importe mayor que 0 | Naturaleza (ingreso/gasto) e importe con signo calculados según el tipo |
| Un ticket solo en un movimiento no anulado (`search_count`) | Comisión e importe neto calculados con el % del método de pago |
| Periodo obligatorio en liquidaciones y nóminas | `btn_confirmar` / `btn_anular` (al anular libera los movimientos liquidados con `write`) |
| Concepto obligatorio en gastos adelantados | `btn_cargar_importe`: copia el importe pendiente de la cuota, el total del ticket o la suma liquidada |
| Un movimiento confirmado no puede tener fecha futura | `write`: un anulado no se reactiva; confirmado/anulado solo cambia estado, liquidación y línea de presupuesto |
| Caja o cuenta bancaria, pero no las dos | `unlink`: no se borran movimientos confirmados |
| Método de pago, caja y cuenta activos | `onchange` del importe (valor absoluto) y del tipo (limpia periodo y categoría, aviso) |
| Cuota de socio → cuota; consumo en barra → ticket | |
| Naturaleza coherente con la categoría y la línea de presupuesto | |
| La línea de presupuesto pertenece a un presupuesto aprobado | |
| Liquidaciones: solo dentro de una liquidación de cuenta y sin anidar | |
| Lo pagado de una cuota no supera su importe final | |

### Cuota (`upoferia.cuota`)
| Validaciones | Reglas de negocio |
|---|---|
| Referencia no vacía | Referencia `CUO-AAAA-NNN`, ejercicio y fecha de emisión por defecto |
| Ejercicio en un rango razonable | Descuento e importe final calculados con la bonificación |
| Emisión dentro del ejercicio | Importe pagado y pendiente a partir de los movimientos confirmados |
| Vencimiento posterior a la emisión y dentro del plazo de la periodicidad | Estado de pago calculado (pendiente, parcial, pagada, vencida) |
| No repetir socio + tipo + ejercicio (salvo mensuales) | `create`: copia el importe base del tipo de cuota (`browse`) |
| Tipo de cuota y bonificación activos | `write`: bloquea cambios con pagos; recopia el importe si cambia el tipo |
| | `unlink`: no se borran cuotas con pagos |
| | `btn_registrar_pago` (crea el movimiento), `btn_renovar` (crea la del año siguiente), `btn_actualizar_importe` |
| | `onchange` de emisión/periodicidad (propone ejercicio y vencimiento) y de vencimiento |

### Presupuesto (`upoferia.presupuesto`)
| Validaciones | Reglas de negocio |
|---|---|
| Nombre no vacío | Ingresos, gastos y saldo previstos (de las líneas) |
| Ejercicio válido | Ingresos, gastos y saldo reales, % de ejecución y líneas excedidas |
| Fecha de fin posterior a la de inicio | `btn_aprobar`, `btn_volver_borrador` (solo sin movimientos), `btn_cerrar` |
| El periodo incluye el ejercicio | `btn_crear_siguiente`: copia el presupuesto al año siguiente con `(0, 0, vals)` |
| Sin solapamiento con otros presupuestos (`search`) | `write`: un cerrado no se reabre; fuera de borrador solo cambia el estado |
| Para aprobar: tener líneas y no gastar más de lo que ingresa | `unlink`: solo borradores · `onchange` de ejercicio y fechas |

### Línea de presupuesto (`upoferia.linea_presupuesto`)
| Validaciones | Reglas de negocio |
|---|---|
| Concepto de al menos 3 caracteres | Importe realizado, desviación, % de ejecución y si está excedida |
| Concepto no repetido en el presupuesto (`ilike`) | `btn_imputar_movimientos`: busca movimientos confirmados sin imputar de su categoría y periodo y los asigna con `write` |
| Importe previsto no negativo | `unlink`: solo en presupuestos en borrador |
| La categoría es del mismo tipo que la línea | `onchange` del tipo (vacía la categoría) y del importe |
| Solo se modifica con el presupuesto en borrador | Se borra en cascada con su presupuesto |

### Tipo de cuota (`upoferia.tipo_cuota`)
| Validaciones | Reglas de negocio |
|---|---|
| Nombre no vacío | Nº de cuotas, recaudado y pendiente de cobro |
| Nombre de 3 a 50 caracteres | `btn_actualizar_cuotas_pendientes`: aplica el importe a las cuotas sin pagar (`filtered` + `write`) |
| Nombre no repetido (`ilike`) | `btn_activar` / `btn_desactivar` |
| Importe mayor que 0 | `unlink`: no se borran tipos con cuotas |
| Importe máximo 5000 € | `onchange` del nombre (normaliza) y del importe |

### Bonificación (`upoferia.bonificacion`)
| Validaciones | Reglas de negocio |
|---|---|
| Nombre no vacío | Nº de cuotas y total descontado |
| Nombre de 3 a 50 caracteres | `write`: no cambia el % si ya se aplicó a cuotas pagadas |
| El nombre contiene letras | `unlink`: no se borran si están aplicadas |
| Nombre no repetido (`ilike`) | `btn_activar` / `btn_desactivar` |
| Porcentaje entre 0 (excluido) y 100 | `onchange` del nombre y del porcentaje (lo ajusta a 0-100 y avisa) |

### Método de pago (`upoferia.metodo_pago`)
| Validaciones | Reglas de negocio |
|---|---|
| Nombre no vacío | Nº de movimientos, total movido y total en comisiones |
| Nombre de 3 a 30 caracteres | `btn_activar` / `btn_desactivar` |
| Nombre no repetido (`ilike`) | `unlink`: no se borran métodos usados |
| Comisión entre 0 y 100 % | `onchange` del nombre y de la comisión (aviso si supera el 10 %) |
| Debe quedar al menos uno activo (`search_count`) | `onchange` al desactivar (aviso) |

### Caja (`upoferia.caja`)
| Validaciones | Reglas de negocio |
|---|---|
| Nombre no vacío | Entradas, salidas, saldo y nº de movimientos confirmados |
| Nombre de 3 a 40 caracteres | `btn_activar` / `btn_desactivar` |
| Nombre no repetido (`ilike`) | `unlink`: no se borran cajas con movimientos |
| Una caja activa indica su ubicación | `onchange` de nombre y ubicación (normaliza espacios) |
| No se desactiva con saldo | `onchange` al desactivar (aviso) |

### Cuenta bancaria (`upoferia.cuenta_bancaria`)
| Validaciones | Reglas de negocio |
|---|---|
| IBAN válido (formato y dígito de control módulo 97) | IBAN formateado en grupos de 4 y saldo calculado |
| Banco no vacío | `create`/`write`: guarda el IBAN sin espacios y en mayúsculas |
| Titular no vacío | `write`: no cambia el IBAN si ya tiene movimientos |
| El titular contiene letras | `unlink`: no se borran cuentas con movimientos · `btn_activar` / `btn_desactivar` |
| No se desactiva con saldo | `onchange` del IBAN (normaliza y avisa si no es válido) y al desactivar |

### Categoría económica (`upoferia.categoria_economica`)
| Validaciones | Reglas de negocio |
|---|---|
| Nombre no vacío | Total previsto, total realizado y nº de movimientos |
| Nombre de 3 a 50 caracteres | `btn_clasificar_movimientos`: asigna la categoría a los borradores sin categoría de su tipo (`search` + `filtered` + `write`) |
| El nombre contiene letras | `unlink`: no se borran categorías en uso |
| Nombre no repetido (`ilike`) | `onchange` del nombre (normaliza) |
| No cambia de tipo si ya se usa en movimientos o líneas del otro tipo | `onchange` del tipo (aviso si ya existía) |

## S03 Barra

### Ticket (`upoferia.ticket`)
| Validaciones | Reglas de negocio |
|---|---|
| Referencia no vacía | Referencia automática `TCK-AAAA-NNNN` |
| Sin fecha futura | Total, nº de líneas, unidades y XP total calculados de las líneas |
| Tarifa activa en tickets abiertos | Indicador de cobrado en tesorería (movimiento confirmado) |
| Para cobrar: tener líneas y total mayor que 0 | `btn_cobrar`: cierra el ticket y crea el movimiento «Consumo en barra» (`env[...].create`) |
| No se anula si ya está cobrado en tesorería | `btn_anular` (anula también los movimientos en borrador), `btn_reabrir`, `btn_aplicar_tarifa` |
| | `write`: un ticket cobrado o anulado solo cambia de estado · `unlink`: no se borran cobrados |
| | `onchange` de la fecha (pone la actual) y de la tarifa (recalcula precios) |

### Línea de ticket (`upoferia.linea_ticket`)
| Validaciones | Reglas de negocio |
|---|---|
| Número de línea mayor que 0 | Subtotal y XP de la línea calculados |
| Cantidad entre 1 y 99 | `create`: número de línea consecutivo y precio según la tarifa del ticket |
| Precio no negativo | `unlink`: no se borran líneas de tickets cerrados |
| El producto está a la venta | `onchange` del producto (precio de la tarifa) |
| El producto no se repite en el ticket (`search_count`) | `onchange` de cantidad y precio (corrige y avisa) |
| Solo se modifican líneas de tickets abiertos | Se borran en cascada con su ticket |

### Producto (`upoferia.producto`)
| Validaciones | Reglas de negocio |
|---|---|
| Código interno de 3 a 20 caracteres en mayúsculas, números, `-` y `_` | Unidades y total vendidos calculados |
| Nombre no vacío | `create`: normaliza el código · `write`: no cambia el código si ya se vendió |
| Precio entre 0 y 500 €, y con precio si está a la venta | `unlink`: no se borran productos vendidos · `btn_activar` / `btn_desactivar` |
| XP no negativa | `onchange` del nombre (propone el código), código, alérgenos (normaliza y quita repetidos) |
| Alérgenos entre los 14 de declaración obligatoria | `onchange` de precio y XP (corrige y avisa) |
| Se asigna a un tipo sin subtipos | |

### Tipo de producto (`upoferia.tipo_producto`)
| Validaciones | Reglas de negocio |
|---|---|
| Nombre no vacío | Ruta completa («Bebidas / Refrescos») y nivel calculados de forma recursiva |
| Nombre de 3 a 40 caracteres | Nº de productos |
| Nombre no repetido (`ilike`) | `btn_mover_productos_al_padre` (`write` sobre los productos) |
| Sin ciclos en la jerarquía (`_has_cycle`) | `unlink`: no se borran tipos con productos o subtipos |
| Máximo 3 niveles | `onchange` del nombre y del padre (quita un padre de tercer nivel) |

### Tarifa (`upoferia.tarifa`)
| Validaciones | Reglas de negocio |
|---|---|
| Nombre no vacío | Nº de tickets y total vendido |
| Nombre no repetido (`ilike`) | `precio_de(producto)`: precio de socio con el ajuste de la tarifa (lo usan ticket y línea) |
| Moneda ISO de 3 letras | `write`: no cambia el ajuste si hay tickets cobrados · `unlink`: no se borran con tickets |
| Ajuste entre -100 % (excluido) y +200 % | `btn_activar` / `btn_desactivar` |
| Debe quedar al menos una activa | `onchange` del nombre, la moneda (mayúsculas y aviso) y el ajuste |
