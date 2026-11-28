import json
import os
from datetime import date

# Definir constantes globales
CARPETA = os.path.dirname(os.path.abspath(__file__))
ARCHIVO = os.path.join(CARPETA, "mis_finanzas.json")
CATEGORIAS_VALIDAS = [
    "comida",
    "gasolina",
    "arriendo",
    "deudas",
    "ocio",
    "sueldo",
    "ventas",
    "otros"
]

PRESUPUESTO = {
    "comida": 100000,
    "gasolina": 50000,
    "arriendo":60000
    }

def formato_moneda(monto):
    numero = f"{abs(monto):,.0f}".replace(",",".")
    if monto <0:
        return f"-${numero}"
    return f"${numero}"

def cargar_datos():
    """ Carga los datos si el archivo existe """
    try:
        with open(ARCHIVO, "r", encoding="utf-8") as archivo:
            return json.load(archivo)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        print("❌ El archivo está corrupto")
        return []

def guardar_datos(data):
    """ Guarda la lista en el archivo """
    with open(ARCHIVO, "w", encoding="utf-8") as archivo:
        json.dump(data, archivo, indent=2, ensure_ascii=False)
    print("💾 Guardados!")

def agregar_transaccion(transacciones, transaccion):
    transacciones.append(transaccion)
    guardar_datos(transacciones)
    print(f"✅ '{transaccion['descripcion']}' ha sido registrado con {formato_moneda(transaccion['monto'])} en {transaccion['categoria']}")

def mostrar_resumen(transacciones):
    print("\n --- 📋 RESUMEN DE MOVIMIENTOS ---")
    if not transacciones:
        print("Todavía no tiene movimientos")
        return

    ingresos = [t for t in transacciones if t['monto'] > 0]
    egresos = [t for t in transacciones if t['monto'] < 0]

    print("\n---------------------------------------")
    print(f"{'INGRESOS': ^15} | {'': ^15} | {'': ^12} | {'': ^15}")
    print("---------------------------------------")
    for t in ingresos:
        print(f"{t['categoria']: <15} | {formato_moneda(t['monto']): >15} | {t['fecha']: <12} | {t['descripcion']: <15}")

    print("\n---------------------------------------")
    print(f"{'EGRESOS': ^15} | {'': ^15} | {'': ^12} | {'': ^15}")
    print("---------------------------------------")
    for t in egresos:
        print(f"{t['categoria']: <15} | {formato_moneda(t['monto']): >15} | {t['fecha']: <12} | {t['descripcion']: <15}")

    total = sum(t['monto'] for t in transacciones)
    print(f"{'SALDO ACTUAL': <15} | {formato_moneda(total): >15} | {'': <12} | {'': <15}")
    print("-" * 65)

def mostrar_gastos_por_categoria(transacciones):
    total_ingresos = sum(t['monto'] for t in transacciones if t['monto'] > 0)
    total_gastos = sum(t['monto'] for t in transacciones if t['monto'] < 0)
    
    print("\n--- 📊 RESUMEN GENERAL ---")
    print("\n")
    print(f"{'CONCEPTO':<20} | {'VALOR':>15}")
    print("-" * 38)
    print(f"{'Total que entró':<20} | {formato_moneda(total_ingresos):>15}")
    print(f"{'Total que salió':<20} | {formato_moneda(total_gastos):>15}")
    print(f"{'Te quedó':<20} | {formato_moneda(total_ingresos + total_gastos):>15}")
    print("-" * 38)

    print("\n--- 🥇 ¿EN QUÉ GASTO MÁS? (Ordenado de mayor a menor) ---")
    print("\n")
    print(f"{'CATEGORÍA':<20} | {'GASTO':>15}")
    print("-" * 38)

    gastos_por_cat = {}
    for t in transacciones:
        if t['monto'] < 0:
            cat = t['categoria']
            gastos_por_cat[cat] = gastos_por_cat.get(cat, 0) + t['monto']

    ordenados = sorted(gastos_por_cat.items(), key=lambda x: x[1])
    for categoria, total in ordenados:
        print(f"{categoria:<20} | {formato_moneda(total):>15}")
        if categoria in PRESUPUESTO:
            limite = PRESUPUESTO[categoria]
            falta = limite + total
            if falta >= 0:
                print(f"{'  -> Presupuesto':<20} | {formato_moneda(limite):>15} ✅ Te quedan {formato_moneda(falta)}")
            else:
                print(f"{'  -> Presupuesto':<20} | {formato_moneda(limite):>15} 🚨 Te pasaste")
    print("-" * 38)

def pedir_monto():
    while True:
        try:
            monto = float(input("Monto: "))
            if monto <= 0:
                print("❌ El monto debe ser mayor que cero.")
                continue

            return monto
        except ValueError:
            print("❌ Debes ingresar un número válido.")

def pedir_categoria():
    while True:
        categoria = input("Categoria:").lower()

        if categoria in CATEGORIAS_VALIDAS:
            return categoria

        print("❌ Categoría no válida.")
        print("Categorías disponibles")

        for cat in CATEGORIAS_VALIDAS:
            print("-", cat)

def agregar_ingreso(transacciones):
    desc = input("Descripción del ingreso :")
    monto = pedir_monto()
    categoria = pedir_categoria()
    transaccion = {
        "descripcion": desc,
        "monto": monto,
        "categoria": categoria,
        "fecha": str(date.today())
    }
    agregar_transaccion(transacciones, transaccion)

def agregar_gasto(transacciones):
    desc = input("Descripción del gasto:")
    monto = pedir_monto()
    categoria = pedir_categoria()

    # --- Aqui empieza el aviso ---
    if categoria in PRESUPUESTO:
        ya_gastado = sum(t['monto'] for t in transacciones if t ['categoria'] ==categoria and t['monto'] <0)
        #ya_gastado es negativo, lo volvemos positivo para comparar
        total_con_este = abs(ya_gastado) +monto
        limite = PRESUPUESTO[categoria]
        queda = limite - total_con_este

        if queda < 0:
            print(f"🚨 ¡OJO! Con este gasto te pasa por {formato_moneda(abs(queda))} de tu presupuesto de {categoria}")
        elif queda < limite * 0.2:
            print(f"⚠️ ¡Cuidado! Solo te quedan {formato_moneda(queda)} en {categoria}")
        else:
            print(f"✅ Te quedan {formato_moneda(queda)} en {categoria} despues de este gasto")

    # --- Aqui termina el aviso ---

    transaccion = {
        "descripcion": desc,
        "monto": -monto,
        "categoria": categoria,
        "fecha": str(date.today())
    }
    agregar_transaccion(transacciones, transaccion)

def limpiar_lista(transacciones):
    confirmar = input("¿Seguro que quieres borrar TODO? Escribe SI para confirmar:")
    if confirmar.lower() == "si":
        transacciones.clear()
        print("✅ Lista limpiada. Empezamos de cero.")
        guardar_datos(transacciones)
    else:
        print("Ok, no se borró nada.")

def borrar_un_movimiento(transacciones):
    if not transacciones:
        print("No hay nada para borrar.")
        return
    print("\n--- ¿Cual quieres borrar? ---")
    for i, t in enumerate(transacciones):
        print(f"{i+1}. {t['fecha']} | {t['categoria']} | {formato_moneda(t['monto'])} | {t['descripcion']}")

    try:
        numero = int(input("Escribe el numero a borrar (0 para cacelar):"))
        if numero == 0:
            print("Ok, no se borro nada.")
            return
        borrado = transacciones.pop(numero - 1)
        guardar_datos(transacciones)
        print(f"✅ Borrado: {borrado['descripcion']}")
    except (ValueError, IndexError):
        print("❌ Numero no valido.")

def menu():
    transacciones = cargar_datos()
    while True:
        print("\n--- MI APP DE FINANZAS ---")
        print("1. Añadir Ingreso (+)")
        print("2. Añadir Gasto (-)")
        print("3. Ver Resumen")
        print("4. Ver Gastos por Categoria")
        print("5. Limpiar Lista")
        print("6. Borrar un movimiento")
        print("7. Salir")

        opcion = input("Selecciona una opción : ")

        if opcion == "1":
            agregar_ingreso(transacciones)
        elif opcion == "2":
            agregar_gasto(transacciones)
        elif opcion == "3":
            mostrar_resumen(transacciones)
        elif opcion == "4":
            mostrar_gastos_por_categoria(transacciones)
        elif opcion == "5":
            limpiar_lista(transacciones)
        elif opcion == "6":
            borrar_un_movimiento(transacciones)
        elif opcion == "7":
            print("¡Hasta luego!")
            guardar_datos(transacciones)
            break
        else:
            print("❌ Opción no válida, inténtalo de nuevo.")

if __name__ == "__main__":
    menu()
