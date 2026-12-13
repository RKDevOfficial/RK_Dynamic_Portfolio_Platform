from django.core.exceptions import ValidationError

def max_file_size(value):
    if value.size > 5 * 1024 * 1024:
        raise ValidationError('Files must not exceed 5 MiB.')

def pdf_signature(value):
    if not value:
        return
    position = value.tell()
    try:
        value.seek(0)
        if value.read(5) != b'%PDF-':
            raise ValidationError('Upload a valid PDF file.')
    finally:
        value.seek(position)
