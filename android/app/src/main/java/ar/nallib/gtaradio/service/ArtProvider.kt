package ar.nallib.gtaradio.service

import android.content.ContentProvider
import android.content.ContentValues
import android.content.Context
import android.net.Uri
import android.os.ParcelFileDescriptor
import java.io.File
import java.io.FileNotFoundException

/**
 * Sirve las portadas de las emisoras (PNG ya armados por el servicio en cache/art/) como content://, para que cada
 * tema de la cola lleve una URI y no los bytes de la imagen: con los bytes, Media3 decodificaba una portada por tema
 * en cada cambio de emisora (80 en Flash FM de VI) y se las pasaba todas al sistema, y eso demoraba el cambio.
 * Android Auto también lee estas URIs. Son sólo logos: el provider es de sólo lectura y no pide permiso.
 */
class ArtProvider : ContentProvider() {
    override fun onCreate() = true

    override fun openFile(uri: Uri, mode: String): ParcelFileDescriptor {
        val name = uri.lastPathSegment ?: throw FileNotFoundException(uri.toString())
        val dir = dir(context!!)
        val f = File(dir, name)
        if (f.parentFile != dir || !f.isFile) throw FileNotFoundException(uri.toString())
        return ParcelFileDescriptor.open(f, ParcelFileDescriptor.MODE_READ_ONLY)
    }

    override fun getType(uri: Uri) = "image/png"
    override fun query(uri: Uri, p: Array<out String>?, s: String?, a: Array<out String>?, o: String?) = null
    override fun insert(uri: Uri, values: ContentValues?) = null
    override fun delete(uri: Uri, s: String?, a: Array<out String>?) = 0
    override fun update(uri: Uri, values: ContentValues?, s: String?, a: Array<out String>?) = 0

    companion object {
        fun dir(context: Context) = File(context.cacheDir, "art").apply { mkdirs() }

        /** Guarda el PNG de la emisora (si cambió) y devuelve su URI; el tamaño va en la URI para que no quede vieja en cachés. */
        fun uriFor(context: Context, stationId: String, png: ByteArray): Uri {
            val f = File(dir(context), "$stationId.png")
            if (f.length() != png.size.toLong()) {
                val tmp = File(f.parentFile, "${f.name}.tmp")
                tmp.writeBytes(png); tmp.renameTo(f)
            }
            return Uri.parse("content://${context.packageName}.art/${f.name}?v=${png.size}")
        }
    }
}
