from django.shortcuts import render
from .models import QRCode
import qrcode
from django.core.files.storage import FileSystemStorage
from io import BytesIO
from django.core.files.base import ContentFile
from django.conf import settings
from pathlib import Path
from PIL import Image

try:
   from pyzbar.pyzbar import decode
except Exception:
   decode = None


def generateqr(request):
    if request.method == 'POST':
         data = request.POST.get('data')
         mobile_number = request.POST.get('mobile_number') 

         if mobile_number and len(mobile_number) == 10 and mobile_number.isdigit():
            qr_content = f"{data}|{mobile_number}"
            qr = qrcode.make(qr_content)
            qr_image_io = BytesIO() #create byte io stream
            qr.save(qr_image_io, format='PNG')
            qr_image_io.seek(0)#reset the position of stream

            #define storage location 
            qr_storage_path = Path(settings.MEDIA_ROOT) / 'qr_codes'
            fs = FileSystemStorage(location=qr_storage_path,base_url='media/qr_codes/')
            filename = f"{data}_{mobile_number}.png"
            qr_image_content = ContentFile(qr_image_io.read(),name=filename)
            file_path = fs.save(filename,qr_image_content)
            qr_image_url = fs.url(filename)

            #save the qr code to database
            QRCode.objects.create(data=data,mobile_number=mobile_number)
            return render(request,'scanner/generate.html',{'qr_image_url': qr_image_url})

         return render(request, 'scanner/generate.html', {
             'error': 'Enter a valid 10-digit mobile number.'
         })
    
       
def scanner(request):
   result = None

   if request.method == 'POST':
      if decode is None:
         return render(request, 'scanner/scanner.html', {
            'error': 'QR decoding is unavailable because pyzbar/libzbar is not installed correctly on this machine.'
         })

      mobile_number = request.POST.get('mobile_number', '').strip()
      qr_image = request.FILES.get('qr_image')

      if not mobile_number or len(mobile_number) != 10 or not mobile_number.isdigit():
         return render(request, 'scanner/scanner.html', {
            'error': 'Enter a valid 10-digit mobile number.'
         })

      if not qr_image:
         return render(request, 'scanner/scanner.html', {
            'error': 'Upload a QR image.'
         })

      try:
         image = Image.open(qr_image)
         decoded_objects = decode(image)

         if not decoded_objects:
            result = 'No QR code found in the uploaded image.'
         else:
            qr_content = decoded_objects[0].data.decode('utf-8').strip()
            parts = qr_content.split('|', 1)

            if len(parts) != 2:
               result = 'Invalid QR code content.'
            else:
               qr_data, qr_mobile_number = parts
               if qr_mobile_number == mobile_number:
                  result = f'QR code is valid. Data: {qr_data}, Mobile Number: {qr_mobile_number}'
               else:
                  result = 'Mobile number does not match the QR code.'
      except Exception as e:
         result = f'Error processing QR code: {str(e)}'

   return render(request, 'scanner/scanner.html', {'result': result})
   
    
 
# Create your views here.
