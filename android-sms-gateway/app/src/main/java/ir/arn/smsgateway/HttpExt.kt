package ir.arn.smsgateway

internal fun String.asMediaType() = okhttp3.MediaType.Companion.toMediaType(this)
