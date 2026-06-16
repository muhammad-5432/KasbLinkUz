import os
import django
import random
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'root.settings')
django.setup()

from apps.models import (
    Region, District, Section, Job, Service, User, Worker,
    WorkerService, PortfolioMedia, JobPost, SavedWorker, Review
)

def run():
    print("Ma'lumotlar bazasiga soxta (seed) ma'lumotlar kiritilmoqda (Mavjud fixture'larga asoslanib)...")
    
    regions = list(Region.objects.all())
    districts = list(District.objects.all())
    sections = list(Section.objects.all())
    jobs = list(Job.objects.all())
    
    if not regions or not districts or not sections or not jobs:
        print("Xatolik: Baza bo'sh. Iltimos oldin loaddata qiling.")
        return

    # Fake Profile Images
    fake_images = [
        "https://randomuser.me/api/portraits/men/32.jpg",
        "https://randomuser.me/api/portraits/men/44.jpg",
        "https://randomuser.me/api/portraits/men/86.jpg",
        "https://randomuser.me/api/portraits/men/91.jpg",
        "https://randomuser.me/api/portraits/men/11.jpg",
        "https://randomuser.me/api/portraits/men/22.jpg",
        "https://randomuser.me/api/portraits/men/33.jpg",
        "https://randomuser.me/api/portraits/men/55.jpg",
    ]

    # 1. Create Workers
    for i in range(1, 16): # 15 workers
        username = f"worker_{i}"
        if not User.objects.filter(username=username).exists():
            d = random.choice(districts)
            u = User.objects.create_user(
                username=username,
                email=f"worker{i}@example.com",
                password="password123",
                role=User.Role.WORKER,
                phone=f"+9989012345{i:02d}",
                first_name=f"Usta {i}",
                last_name="To'rayev",
                region=d.region,
                district=d,
                is_onboarded=True
            )
            
            # Using random image logic
            u.profile_image = random.choice(fake_images) if i % 2 == 0 else None
            u.save()
            
            w = Worker.objects.create(
                user=u,
                bio=f"Men o'z ishimning ustasiman. Sifatli va tez xizmat ko'rsataman. Kafolati bor.",
                experience_years=random.choice(['1-3', '3-5', '5-10', '10+']),
                avg_rating=Decimal(random.uniform(4.0, 5.0)).quantize(Decimal('0.1')),
                review_count=random.randint(5, 50),
                is_available=True
            )
            
            # Select random job that has services
            jobs_with_services = [j for j in jobs if Service.objects.filter(job=j).exists()]
            if jobs_with_services:
                selected_job = random.choice(jobs_with_services)
                job_services = list(Service.objects.filter(job=selected_job))
                worker_services = random.sample(job_services, k=random.randint(1, len(job_services)))
                
                for ws in worker_services:
                    WorkerService.objects.get_or_create(
                        worker=w,
                        service=ws,
                        price=Decimal(random.randint(5, 50) * 10000)
                    )
    
    # 2. Create Customers and interactions
    for i in range(1, 6):
        username = f"customer_{i}"
        if not User.objects.filter(username=username).exists():
            d = random.choice(districts)
            u = User.objects.create_user(
                username=username,
                email=f"customer{i}@example.com",
                password="password123",
                role=User.Role.CUSTOMER,
                phone=f"+9989312345{i:02d}",
                first_name=f"Mijoz {i}",
                last_name="Mijozov",
                region=d.region,
                district=d,
                is_onboarded=True
            )
            
            # Post a job
            JobPost.objects.create(
                user=u,
                section=random.choice(sections),
                job=random.choice(jobs),
                region=u.region,
                district=u.district,
                title=f"Menga zudlik bilan yordam kerak - #{i}",
                description="Zudlik bilan ishni bitirish kerak. Narxini kelishamiz."
            )
            
            # Save some workers
            w = Worker.objects.order_by('?').first()
            if w:
                SavedWorker.objects.get_or_create(user=u, worker=w)
                
            # Add some reviews
            w2 = Worker.objects.order_by('?').first()
            if w2:
                Review.objects.create(
                    worker=w2,
                    user=u,
                    rating=random.randint(4, 5),
                    comment="Ajoyib usta ekan, hammaga tavsiya qilaman. Tez va sifatli ishladi."
                )
    
    print("Ajoyib! Barcha test ma'lumotlar mavjud fixture larga asoslanib saqlandi.")

if __name__ == '__main__':
    run()
