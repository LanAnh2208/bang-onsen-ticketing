import os
import sys
import random
import uuid
from datetime import date, datetime, time, timedelta
from decimal import Decimal

# Cho phép chạy độc lập bằng `python seed_data.py`
if __name__ == "__main__":
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    if BASE_DIR not in sys.path:
        sys.path.insert(0, BASE_DIR)
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bang_onsen.settings")
    try:
        import django
        django.setup()
    except Exception:
        # Tự động dò tìm file settings.py nếu tên project khác bang_onsen
        for entry in os.listdir(BASE_DIR):
            settings_path = os.path.join(BASE_DIR, entry, "settings.py")
            if os.path.isfile(settings_path):
                os.environ["DJANGO_SETTINGS_MODULE"] = f"{entry}.settings"
                import django
                django.setup()
                break

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from core.models import (
    User,
    Customer,
    Service,
    ServicePrice,
    PriceAuditLog,
    Voucher,
    Order,
    OrderItem,
    PaymentTransaction,
    ShiftReconciliation,
)


# ==============================================================================
# HẰNG SỐ & DỮ LIỆU MẪU CHUẨN
# ==============================================================================
FIRST_NAMES = [
    "Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Võ",
    "Đặng", "Bùi", "Đỗ", "Hồ", "Ngô", "Dương", "Lý", "Trương", "Đinh", "Mai",
]
MIDDLE_NAMES = [
    "Văn", "Thị", "Minh", "Hoàng", "Thanh", "Ngọc", "Quốc", "Gia", "Anh",
    "Đức", "Bảo", "Phương", "Thùy", "Khánh", "Hữu", "Xuân", "Tuấn", "Lan",
]
LAST_NAMES = [
    "An", "Anh", "Bình", "Châu", "Dũng", "Dương", "Giang", "Hà", "Hải", "Hằng",
    "Hiếu", "Hoa", "Hùng", "Huy", "Hương", "Khang", "Khoa", "Kiên", "Lâm", "Linh",
    "Long", "Mai", "Minh", "My", "Nam", "Nga", "Ngân", "Nghĩa", "Ngọc", "Nhung",
    "Phong", "Phúc", "Phương", "Quân", "Quang", "Quỳnh", "Sơn", "Tâm", "Tân",
    "Thảo", "Thắng", "Thành", "Thịnh", "Thu", "Thủy", "Tiên", "Trang", "Trinh",
    "Trung", "Tú", "Tuấn", "Tùng", "Uyên", "Vân", "Việt", "Vinh", "Vy", "Yến",
]

PHONE_PREFIXES = ["090", "091", "093", "094", "096", "097", "098", "032", "035", "070", "079", "083", "085"]
QUANG_TRI_PREFIXES = ["044", "045"]  # 044: Quảng Bình (cũ/sáp nhập), 045: Quảng Trị
OTHER_PROVINCE_PREFIXES = ["048", "049", "046", "001", "079", "040", "038", "051", "052"]
BANK_CODES = ["NCB", "VCB", "TCB", "MB", "BIDV", "ACB", "VPB", "VIB"]

VARIANCE_NOTES = [
    "Thối nhầm tiền lẻ cho đoàn khách buổi sáng, lễ tân đã kiểm đếm lại cuối ca.",
    "Khách thanh toán thiếu tiền lẻ lúc cao điểm, nhân viên đã xác nhận bù quỹ.",
    "Dư tiền lẻ do khách không nhận lại tiền thừa dưới 20.000đ.",
    "Lệch kiểm đếm tiền mặt cuối ca, đã lập biên bản đối chiếu cùng quản lý.",
]


def make_aware_dt(d: date, hour: int, minute: int, second: int = 0) -> datetime:
    tz = timezone.get_current_timezone()
    return timezone.make_aware(datetime.combine(d, time(hour, minute, second)), tz)


def random_phone(rng: random.Random, used_phones: set) -> str:
    while True:
        phone = rng.choice(PHONE_PREFIXES) + f"{rng.randint(0, 9999999):07d}"
        if phone not in used_phones:
            used_phones.add(phone)
            return phone


def random_cccd(rng: random.Random, is_quang_tri: bool, used_cccds: set) -> str:
    prefixes = QUANG_TRI_PREFIXES if is_quang_tri else OTHER_PROVINCE_PREFIXES
    while True:
        prefix = rng.choice(prefixes)
        gender_century = rng.choice(["0", "1", "2", "3"])
        birth_year = f"{rng.randint(65, 99):02d}" if gender_century in ("0", "1") else f"{rng.randint(0, 8):02d}"
        tail = f"{rng.randint(1, 999999):06d}"
        cccd = f"{prefix}{gender_century}{birth_year}{tail}"
        if cccd not in used_cccds:
            used_cccds.add(cccd)
            return cccd


def run_seed(clear_existing: bool = True):
    rng = random.Random(20261128)
    today = timezone.localdate()
    # Mốc tham chiếu đảm bảo luôn có dữ liệu quá khứ lẫn tương lai 2027
    ref_today = max(today, date(2026, 11, 28))

    print("=" * 72)
    print("BẮT ĐẦU KHỞI TẠO DỮ LIỆU MÔ PHỎNG BANG ONSEN SPA & RESORT")
    print("=" * 72)

    with transaction.atomic():
        if clear_existing:
            print("[1/8] Đang làm sạch dữ liệu cũ...")
            ShiftReconciliation.objects.all().delete()
            PaymentTransaction.objects.all().delete()
            OrderItem.objects.all().delete()
            Order.objects.all().delete()
            PriceAuditLog.objects.all().delete()
            ServicePrice.objects.all().delete()
            Service.objects.all().delete()
            Voucher.objects.all().delete()
            Customer.objects.all().delete()
            User.objects.all().delete()

        # ======================================================================
        # 1. TÀI KHOẢN (2 ADMIN + 5 LỄ TÂN: 4 ACTIVE, 1 INACTIVE)
        # ======================================================================
        print("[2/8] Tạo tài khoản quản trị viên và nhân viên lễ tân...")
        users_spec = [
            ("admin", "Quản trị viên Hệ thống", "admin@bangonsen.vn", "ADMIN", True, True, "Admin@123"),
            ("quanly_onsen", "Trần Quốc Bảo (Quản lý)", "bao.tran@bangonsen.vn", "ADMIN", True, True, "Admin@123"),
            ("letan01", "Lê Thị Thu Hà", "ha.le@bangonsen.vn", "RECEPTIONIST", True, False, "Letan@123"),
            ("letan02", "Nguyễn Hoàng Nam", "nam.nguyen@bangonsen.vn", "RECEPTIONIST", True, False, "Letan@123"),
            ("letan03", "Phạm Ngọc Quỳnh Anh", "quynhanh.pham@bangonsen.vn", "RECEPTIONIST", True, False, "Letan@123"),
            ("letan04", "Võ Đức Minh", "minh.vo@bangonsen.vn", "RECEPTIONIST", True, False, "Letan@123"),
            ("letan05_nghi", "Đặng Thị Mai Lan (Đã nghỉ)", "lan.dang@bangonsen.vn", "RECEPTIONIST", False, False, "Letan@123"),
        ]
        admin_users = []
        active_receptionists = []
        for uname, fname, email, role, is_active_flag, is_super, raw_pwd in users_spec:
            u = User(
                username=uname,
                full_name=fname,
                email=email,
                role=role,
                is_active=is_active_flag,
                is_staff=True,
                is_superuser=is_super,
            )
            u.set_password(raw_pwd)
            u.save()
            if role == "ADMIN":
                admin_users.append(u)
            elif is_active_flag:
                active_receptionists.append(u)

        main_admin = admin_users[0]

        # ======================================================================
        # 2. DỊCH VỤ, BẢNG GIÁ & LỊCH SỬ ĐIỀU CHỈNH GIÁ
        # ======================================================================
        print("[3/8] Tạo 3 gói dịch vụ Onsen, bảng giá công bố/Quảng Trị & lịch sử điều chỉnh giá...")
        # Tạo Onsen 3 ở trạng thái Active tạm thời để seed các đơn hàng giai đoạn 06-08/2026,
        # sau đó cập nhật sang Inactive (tạm ngừng từ tháng 09/2026) ở bước cuối.
        services_data = [
            {
                "service_id": "ONSEN-01",
                "service_name": "Khu Onsen 1",
                "description": "Gồm 7 bể tắm khoáng trong nhà, 1 phòng xông hơi tinh dầu, 1 phòng xông hơi khô, 5 bể tắm Onsen ngoài trời",
                "daily_capacity": 250,
                "prices": [
                    # (ticket_type, day_type, old_price, old_qt, new_price, new_qt)
                    ("ADULT", "WEEKDAY", Decimal("1000000"), Decimal("729000"), Decimal("1100000"), Decimal("801900")),
                    ("ADULT", "WEEKEND", Decimal("1200000"), Decimal("874800"), Decimal("1300000"), Decimal("947700")),
                    ("CHILD", "WEEKDAY", Decimal("600000"), Decimal("437400"), Decimal("650000"), Decimal("473850")),
                    ("CHILD", "WEEKEND", Decimal("780000"), Decimal("568620"), Decimal("850000"), Decimal("619650")),
                    ("INFANT", "WEEKDAY", Decimal("0"), Decimal("0"), Decimal("0"), Decimal("0")),
                    ("INFANT", "WEEKEND", Decimal("0"), Decimal("0"), Decimal("0"), Decimal("0")),
                ],
                "audit_dt": make_aware_dt(date(2026, 7, 1), 9, 15),
            },
            {
                "service_id": "ONSEN-02",
                "service_name": "Khu Onsen 2",
                "description": "Gồm 5 bể tắm ngâm khoáng trong nhà, 1 phòng xông hơi tinh dầu, 1 xông hơi khô và 5 bể tắm Onsen ngoài trời",
                "daily_capacity": 300,
                "prices": [
                    ("ADULT", "WEEKDAY", Decimal("640000"), Decimal("466560"), Decimal("690000"), Decimal("503010")),
                    ("ADULT", "WEEKEND", Decimal("700000"), Decimal("510300"), Decimal("750000"), Decimal("546750")),
                    ("CHILD", "WEEKDAY", Decimal("450000"), Decimal("328050"), Decimal("490000"), Decimal("357210")),
                    ("CHILD", "WEEKEND", Decimal("500000"), Decimal("364500"), Decimal("550000"), Decimal("400950")),
                    ("INFANT", "WEEKDAY", Decimal("0"), Decimal("0"), Decimal("0"), Decimal("0")),
                    ("INFANT", "WEEKEND", Decimal("0"), Decimal("0"), Decimal("0"), Decimal("0")),
                ],
                "audit_dt": make_aware_dt(date(2026, 7, 15), 10, 30),
            },
            {
                "service_id": "ONSEN-03",
                "service_name": "Khu Onsen 3",
                "description": "Gồm 4 bể ngâm khoáng trong nhà và công viên nước ngoài trời với các trò chơi cầu trượt nước khổng lồ",
                "daily_capacity": 350,
                "prices": [
                    ("ADULT", "WEEKDAY", Decimal("490000"), Decimal("357210"), Decimal("540000"), Decimal("393660")),
                    ("ADULT", "WEEKEND", Decimal("540000"), Decimal("393660"), Decimal("590000"), Decimal("430110")),
                    ("CHILD", "WEEKDAY", Decimal("350000"), Decimal("255150"), Decimal("390000"), Decimal("284310")),
                    ("CHILD", "WEEKEND", Decimal("380000"), Decimal("277020"), Decimal("420000"), Decimal("306180")),
                    ("INFANT", "WEEKDAY", Decimal("0"), Decimal("0"), Decimal("0"), Decimal("0")),
                    ("INFANT", "WEEKEND", Decimal("0"), Decimal("0"), Decimal("0"), Decimal("0")),
                ],
                "audit_dt": make_aware_dt(date(2026, 6, 20), 14, 0),
            },
        ]

        services_map = {}
        price_lookup = {}  # (service_id, ticket_type, day_type) -> ServicePrice

        for s_item in services_data:
            srv = Service.objects.create(
                service_id=s_item["service_id"],
                service_name=s_item["service_name"],
                description=s_item["description"],
                daily_capacity=s_item["daily_capacity"],
                service_status="Active",
            )
            services_map[srv.service_id] = srv

            for t_type, d_type, old_p, old_qt, new_p, new_qt in s_item["prices"]:
                sp = ServicePrice.objects.create(
                    service=srv,
                    ticket_type=t_type,
                    day_type=d_type,
                    price=new_p,
                    quang_tri_price=new_qt,
                )
                price_lookup[(srv.service_id, t_type, d_type)] = sp

                # Ghi nhận 1 lần điều chỉnh giá chính (khung ADULT WEEKDAY) cho mỗi gói
                if t_type == "ADULT" and d_type == "WEEKDAY":
                    log = PriceAuditLog.objects.create(
                        service_price=sp,
                        changed_by=main_admin,
                        old_price=old_p,
                        new_price=new_p,
                        old_quang_tri_price=old_qt,
                        new_quang_tri_price=new_qt,
                    )
                    PriceAuditLog.objects.filter(pk=log.pk).update(changed_at=s_item["audit_dt"])

        # ======================================================================
        # 3. VOUCHER (2 ĐANG HIỆU LỰC, 2 ĐÃ VÔ HIỆU HÓA)
        # ======================================================================
        print("[4/8] Tạo danh sách Voucher (đang hiệu lực & đã vô hiệu)...")
        v_onsen10 = Voucher.objects.create(
            voucher_code="ONSEN10",
            discount_type="Percent",
            discount_value=Decimal("10.00"),
            valid_from=date(2026, 6, 1),
            valid_to=date(2027, 6, 30),
            usage_limit=500,
            used_count=0,
            voucher_status="Active",
        )
        v_bang50k = Voucher.objects.create(
            voucher_code="BANG50K",
            discount_type="Fixed_Amount",
            discount_value=Decimal("50000.00"),
            valid_from=date(2026, 6, 1),
            valid_to=date(2027, 6, 30),
            usage_limit=500,
            used_count=0,
            voucher_status="Active",
        )
        v_summer_off = Voucher.objects.create(
            voucher_code="CHAOHE2026",
            discount_type="Percent",
            discount_value=Decimal("15.00"),
            valid_from=date(2026, 6, 1),
            valid_to=date(2026, 8, 31),
            usage_limit=200,
            used_count=0,
            voucher_status="Inactive",
        )
        v_holiday_off = Voucher.objects.create(
            voucher_code="LE2THANG9",
            discount_type="Fixed_Amount",
            discount_value=Decimal("100000.00"),
            valid_from=date(2026, 8, 25),
            valid_to=date(2026, 9, 10),
            usage_limit=150,
            used_count=0,
            voucher_status="Inactive",
        )
        v_demo99 = Voucher.objects.create(
            voucher_code="DEMO99",
            discount_type="Percent",
            discount_value=Decimal("99.00"),
            valid_from=date(2026, 6, 1),
            valid_to=date(2027, 6, 30),
            usage_limit=500,
            used_count=0,
            voucher_status="Active",
        )
        all_vouchers = [v_onsen10, v_bang50k, v_summer_off, v_holiday_off]

        # ======================================================================
        # 4. KHÁCH HÀNG (1 KHÁCH HÀNG TIÊU BIỂU + 64 KHÁCH HÀNG ĐA DẠNG)
        # ======================================================================
        print("[5/8] Tạo 65 khách hàng (bao gồm 1 khách hàng tiêu biểu test full luồng)...")
        used_phones = {"0905123456"}
        used_cccds = {"045095001234"}

        vip_customer = Customer.objects.create(
            customer_name="Nguyễn Minh Anh",
            phone="0905123456",
            email="minhanh.test@bangonsen.vn",
            cccd_number="045095001234",  # CCCD Quảng Trị đầu 045
        )
        Customer.objects.filter(pk=vip_customer.pk).update(created_at=make_aware_dt(date(2026, 6, 2), 9, 0))

        customers = [vip_customer]
        for idx in range(64):
            full_name = f"{rng.choice(FIRST_NAMES)} {rng.choice(MIDDLE_NAMES)} {rng.choice(LAST_NAMES)}"
            phone = random_phone(rng, used_phones)
            has_email = rng.random() < 0.85
            email = f"khachhang{idx + 1:02d}@example.com" if has_email else None

            # ~42% khách đến từ Quảng Trị (044/045), ~33% tỉnh khác có CCCD, ~25% chưa lưu CCCD
            roll = rng.random()
            if roll < 0.42:
                cccd = random_cccd(rng, True, used_cccds)
            elif roll < 0.75:
                cccd = random_cccd(rng, False, used_cccds)
            else:
                cccd = None

            c = Customer.objects.create(
                customer_name=full_name,
                phone=phone,
                email=email,
                cccd_number=cccd,
            )
            created_day = date(2026, 6, 1) + timedelta(days=rng.randint(0, 175))
            Customer.objects.filter(pk=c.pk).update(
                created_at=make_aware_dt(created_day, rng.randint(8, 20), rng.randint(0, 59))
            )
            customers.append(c)

        # ======================================================================
        # HÀM HỖ TRỢ TẠO ĐƠN VÉ + CHI TIẾT VÉ + THANH TOÁN CHUẨN XÁC
        # ======================================================================
        def calc_voucher_discount(voucher_obj, subtotal: Decimal) -> Decimal:
            if not voucher_obj or subtotal <= 0:
                return Decimal("0")
            if voucher_obj.discount_type == "Percent":
                disc = (subtotal * voucher_obj.discount_value / Decimal("100")).quantize(Decimal("1"))
            else:
                disc = min(subtotal, voucher_obj.discount_value)
            return disc

        def build_order_with_items(
            *,
            customer: Customer,
            channel: str,
            visit_date: date,
            created_dt: datetime,
            items_spec: list,  # [(service_id, ticket_type, qty, cccd_or_none), ...]
            voucher_obj=None,
            payment_method: str = "E_WALLET",
            order_status: str = "Paid",
            ticket_status: str = "UNUSED",
            created_by=None,
            checked_in_by=None,
            checked_in_at=None,
            cancel_time=None,
            exchange_time=None,
            additional_paid_amount: Decimal = Decimal("0"),
            custom_order_id: str = None,
        ) -> Order:
            day_type = ServicePrice.get_day_type_for_date(visit_date)

            computed_lines = []
            raw_subtotal = Decimal("0")
            total_qty = 0

            for srv_id, t_type, qty, cccd_val in items_spec:
                sp = price_lookup[(srv_id, t_type, day_type)]
                unit_p = sp.get_applicable_price(cccd_val)
                line_sub = unit_p * qty
                raw_subtotal += line_sub
                total_qty += qty
                computed_lines.append((services_map[srv_id], t_type, qty, cccd_val, unit_p))

            discount_amt = calc_voucher_discount(voucher_obj, raw_subtotal)
            total_amt = max(Decimal("0"), raw_subtotal - discount_amt)

            if voucher_obj and order_status == "Paid":
                voucher_obj.used_count += 1

            date_part = timezone.localtime(created_dt).strftime("%y%m%d")
            oid = custom_order_id or f"ORD-{date_part}-{uuid.uuid4().hex[:6].upper()}"

            if channel == "COUNTER":
                order_status = "Paid"
                ticket_status = "USED"
                if not checked_in_at:
                    checked_in_at = created_dt
                if not checked_in_by:
                    checked_in_by = created_by

            has_qr = order_status == "Paid" or ticket_status in ("USED", "EXPIRED", "VOID")
            tkt_id = f"TKT-{uuid.uuid4().hex[:10].upper()}" if has_qr else None
            qr_str = f"BOS-{oid}-{uuid.uuid4().hex[:6].upper()}" if has_qr else None

            order = Order.objects.create(
                order_id=oid,
                customer=customer,
                channel=channel,
                total_quantity=max(1, total_qty),
                visit_date=visit_date,
                voucher=voucher_obj,
                discount_amount=discount_amt,
                total_amount=total_amt,
                payment_method=payment_method,
                order_status=order_status,
                ticket_id=tkt_id,
                qr_code=qr_str,
                ticket_status=ticket_status,
                created_time=created_dt,
                cancel_time=cancel_time,
                exchange_time=exchange_time,
                checked_in_at=checked_in_at,
                created_by=created_by,
                checked_in_by=checked_in_by,
            )

            for srv_obj, t_type, qty, cccd_val, unit_p in computed_lines:
                OrderItem.objects.create(
                    order=order,
                    service=srv_obj,
                    ticket_type=t_type,
                    cccd_number=cccd_val,
                    quantity=qty,
                    unit_price=unit_p,
                )

            # Tạo bản ghi PaymentTransaction tương ứng
            if order_status == "New":
                txn = PaymentTransaction.objects.create(
                    order=order,
                    transaction_type="INITIAL",
                    payment_method=payment_method,
                    amount=total_amt,
                    payment_status="Pending",
                )
                PaymentTransaction.objects.filter(pk=txn.pk).update(created_at=created_dt)

            elif order_status == "Paid":
                initial_amount = max(Decimal("0"), total_amt - additional_paid_amount)
                gw_id = f"VNP{rng.randint(10000000, 99999999)}" if payment_method == "E_WALLET" else None
                b_ref = rng.choice(BANK_CODES) if payment_method in ("E_WALLET", "BANK_TRANSFER") else None
                paid_dt = created_dt + timedelta(minutes=rng.randint(1, 5)) if channel == "ONLINE" else created_dt

                txn = PaymentTransaction.objects.create(
                    order=order,
                    transaction_type="INITIAL",
                    payment_method=payment_method,
                    gateway_transaction_id=gw_id,
                    bank_ref=b_ref,
                    amount=initial_amount,
                    payment_status="Success",
                    completed_time=paid_dt,
                )
                PaymentTransaction.objects.filter(pk=txn.pk).update(created_at=created_dt)

                if exchange_time and additional_paid_amount > 0:
                    add_txn = PaymentTransaction.objects.create(
                        order=order,
                        transaction_type="ADDITIONAL",
                        payment_method="E_WALLET",
                        gateway_transaction_id=f"VNP{rng.randint(10000000, 99999999)}",
                        bank_ref=rng.choice(BANK_CODES),
                        amount=additional_paid_amount,
                        payment_status="Success",
                        completed_time=exchange_time,
                    )
                    PaymentTransaction.objects.filter(pk=add_txn.pk).update(created_at=exchange_time)

            elif order_status == "Cancelled":
                paid_dt = created_dt + timedelta(minutes=2)
                ref_dt = cancel_time or (paid_dt + timedelta(hours=3))
                txn_init = PaymentTransaction.objects.create(
                    order=order,
                    transaction_type="INITIAL",
                    payment_method="E_WALLET",
                    gateway_transaction_id=f"VNP{rng.randint(10000000, 99999999)}",
                    bank_ref=rng.choice(BANK_CODES),
                    amount=total_amt,
                    payment_status="Success",
                    completed_time=paid_dt,
                )
                PaymentTransaction.objects.filter(pk=txn_init.pk).update(created_at=created_dt)

                txn_ref = PaymentTransaction.objects.create(
                    order=order,
                    transaction_type="REFUND",
                    payment_method="E_WALLET",
                    gateway_transaction_id=f"RFN{rng.randint(10000000, 99999999)}",
                    bank_ref=rng.choice(BANK_CODES),
                    amount=total_amt,
                    payment_status="Success",
                    completed_time=ref_dt,
                )
                PaymentTransaction.objects.filter(pk=txn_ref.pk).update(created_at=ref_dt)

            return order

        # ======================================================================
        # 5. ĐƠN VÉ CHO KHÁCH HÀNG TIÊU BIỂU (NGUYỄN MINH ANH - 0905123456)
        # ======================================================================
        print("[6/8] Tạo bộ 8 đơn vé chuẩn cho Khách hàng tiêu biểu (Nguyễn Minh Anh - 0905123456)...")
        vip_cccd_qt = vip_customer.cccd_number
        vip_friend_cccd_qt = random_cccd(rng, True, used_cccds)

        # 1) Đơn ONLINE - Chưa check-in, CÓ THỂ ĐỔI & CÓ THỂ HỦY (> 48h trước check-in, chưa đổi lần nào)
        build_order_with_items(
            customer=vip_customer,
            channel="ONLINE",
            visit_date=ref_today + timedelta(days=7),
            created_dt=make_aware_dt(ref_today - timedelta(days=1), 10, 15),
            items_spec=[
                ("ONSEN-02", "ADULT", 1, vip_cccd_qt),
                ("ONSEN-02", "ADULT", 1, None),
                ("ONSEN-02", "CHILD", 1, None),
            ],
            voucher_obj=v_onsen10,
            payment_method="E_WALLET",
            order_status="Paid",
            ticket_status="UNUSED",
            custom_order_id="ORD-VIP-CANMOD",
        )

        # 2) Đơn ONLINE - ĐÃ ĐỔI VÉ 1/1 LẦN, vẫn còn > 48h (khóa nút Đổi vé, vẫn mở nút Hủy vé)
        build_order_with_items(
            customer=vip_customer,
            channel="ONLINE",
            visit_date=ref_today + timedelta(days=10),
            created_dt=make_aware_dt(ref_today - timedelta(days=3), 14, 20),
            items_spec=[
                ("ONSEN-01", "ADULT", 1, vip_cccd_qt),
                ("ONSEN-01", "ADULT", 1, vip_friend_cccd_qt),
            ],
            voucher_obj=v_bang50k,
            payment_method="E_WALLET",
            order_status="Paid",
            ticket_status="UNUSED",
            exchange_time=make_aware_dt(ref_today - timedelta(days=1), 16, 45),
            additional_paid_amount=Decimal("320000"),
            custom_order_id="ORD-VIP-EXCH01",
        )

        # 3) Đơn ONLINE - Chưa check-in nhưng DƯỚI 48 GIỜ (test khóa đổi/hủy do sát giờ check-in)
        build_order_with_items(
            customer=vip_customer,
            channel="ONLINE",
            visit_date=ref_today + timedelta(days=1),
            created_dt=make_aware_dt(ref_today - timedelta(days=4), 19, 10),
            items_spec=[
                ("ONSEN-01", "ADULT", 1, vip_cccd_qt),
            ],
            voucher_obj=None,
            payment_method="E_WALLET",
            order_status="Paid",
            ticket_status="UNUSED",
            custom_order_id="ORD-VIP-LESS48",
        )

        # 4) Đơn ONLINE - ĐÃ CHECK-IN (USED) tại khu nghỉ dưỡng
        past_used_date = date(2026, 10, 18)
        build_order_with_items(
            customer=vip_customer,
            channel="ONLINE",
            visit_date=past_used_date,
            created_dt=make_aware_dt(date(2026, 10, 14), 11, 5),
            items_spec=[
                ("ONSEN-01", "ADULT", 1, vip_cccd_qt),
                ("ONSEN-01", "ADULT", 2, None),
                ("ONSEN-01", "INFANT", 1, None),
            ],
            voucher_obj=v_onsen10,
            payment_method="E_WALLET",
            order_status="Paid",
            ticket_status="USED",
            checked_in_by=active_receptionists[0],
            checked_in_at=make_aware_dt(past_used_date, 9, 25),
            custom_order_id="ORD-VIP-USED01",
        )

        # 5) Đơn ONLINE - QUÁ HẠN CHECK-IN (EXPIRED)
        past_exp_date = date(2026, 9, 24)
        build_order_with_items(
            customer=vip_customer,
            channel="ONLINE",
            visit_date=past_exp_date,
            created_dt=make_aware_dt(date(2026, 9, 20), 15, 40),
            items_spec=[
                ("ONSEN-02", "ADULT", 2, None),
            ],
            voucher_obj=None,
            payment_method="E_WALLET",
            order_status="Paid",
            ticket_status="EXPIRED",
            custom_order_id="ORD-VIP-EXP001",
        )

        # 6) Đơn ONLINE - ĐÃ HỦY & HOÀN TIỀN (Cancelled / VOID)
        build_order_with_items(
            customer=vip_customer,
            channel="ONLINE",
            visit_date=date(2026, 11, 12),
            created_dt=make_aware_dt(date(2026, 11, 5), 8, 50),
            items_spec=[
                ("ONSEN-01", "ADULT", 1, vip_cccd_qt),
                ("ONSEN-01", "CHILD", 1, None),
            ],
            voucher_obj=v_bang50k,
            payment_method="E_WALLET",
            order_status="Cancelled",
            ticket_status="VOID",
            cancel_time=make_aware_dt(date(2026, 11, 8), 14, 15),
            custom_order_id="ORD-VIP-CANC01",
        )

        # 7) Đơn ONLINE - ĐẶT TRƯỚC NĂM 2027 (01/2027)
        build_order_with_items(
            customer=vip_customer,
            channel="ONLINE",
            visit_date=date(2027, 1, 15),
            created_dt=make_aware_dt(ref_today, 9, 30),
            items_spec=[
                ("ONSEN-01", "ADULT", 1, vip_cccd_qt),
                ("ONSEN-02", "ADULT", 1, None),
            ],
            voucher_obj=v_onsen10,
            payment_method="E_WALLET",
            order_status="Paid",
            ticket_status="UNUSED",
            custom_order_id="ORD-VIP-202701",
        )

        # 8) Đơn TẠI QUẦY (COUNTER - Paid / USED, có CCCD Quảng Trị + Trẻ em < 1m)
        counter_visit = date(2026, 8, 12)
        build_order_with_items(
            customer=vip_customer,
            channel="COUNTER",
            visit_date=counter_visit,
            created_dt=make_aware_dt(counter_visit, 10, 12),
            items_spec=[
                ("ONSEN-03", "ADULT", 1, vip_cccd_qt),
                ("ONSEN-03", "CHILD", 1, None),
                ("ONSEN-03", "INFANT", 1, None),
            ],
            voucher_obj=v_summer_off,
            payment_method="CASH",
            order_status="Paid",
            ticket_status="USED",
            created_by=active_receptionists[1],
            checked_in_by=active_receptionists[1],
            checked_in_at=make_aware_dt(counter_visit, 10, 12),
            custom_order_id="ORD-VIP-POS001",
        )

        # ======================================================================
        # 6. SINH 552 ĐƠN HÀNG ĐA DẠNG TỪ THÁNG 06/2026 ĐẾN NĂM 2027 (TỔNG 560 ĐƠN)
        # ======================================================================
        print("[7/8] Sinh 552 đơn vé lịch sử & đặt trước (06/2026 -> 02/2027)...")
        other_customers = customers[1:]

        # Phân bổ trọng số theo từng tháng để biểu đồ Dashboard đẹp, tự nhiên (cao điểm hè T6-T8 & cuối năm)
        month_buckets = [
            (date(2026, 6, 1), date(2026, 6, 30), 82),
            (date(2026, 7, 1), date(2026, 7, 31), 98),
            (date(2026, 8, 1), date(2026, 8, 31), 94),
            (date(2026, 9, 1), date(2026, 9, 30), 64),
            (date(2026, 10, 1), date(2026, 10, 31), 72),
            (date(2026, 11, 1), min(ref_today, date(2026, 11, 30)), 80),
            # Vé đặt trước cuối năm 2026 & đầu năm 2027
            (ref_today + timedelta(days=3), date(2026, 12, 31), 34),
            (date(2027, 1, 1), date(2027, 2, 15), 28),
        ]

        total_created_orders = 8
        for start_d, end_d, count_in_bucket in month_buckets:
            if start_d > end_d:
                continue
            span_days = (end_d - start_d).days

            for _ in range(count_in_bucket):
                cust = rng.choice(other_customers)
                v_date = start_d + timedelta(days=rng.randint(0, span_days))
                is_future = v_date > ref_today

                # Kênh bán: vé tương lai chắc chắn ONLINE; quá khứ/hiện tại ~52% ONLINE, ~48% COUNTER
                if is_future:
                    channel = "ONLINE"
                else:
                    channel = "ONLINE" if rng.random() < 0.52 else "COUNTER"

                # Thời điểm tạo đơn
                if channel == "COUNTER":
                    c_date = v_date
                    # Phân bổ đều ca sáng (08:00-13:55) và ca tối (14:00-20:45)
                    if rng.random() < 0.55:
                        c_hour = rng.randint(8, 13)
                    else:
                        c_hour = rng.randint(14, 20)
                    created_dt = make_aware_dt(c_date, c_hour, rng.randint(0, 59), rng.randint(0, 59))
                else:
                    lead_days = rng.randint(1, 14)
                    c_date = min(ref_today, v_date - timedelta(days=lead_days))
                    created_dt = make_aware_dt(c_date, rng.randint(7, 22), rng.randint(0, 59), rng.randint(0, 59))

                # Chọn gói dịch vụ: Onsen 3 chỉ có trước 01/09/2026
                if v_date < date(2026, 9, 1):
                    available_srvs = ["ONSEN-01", "ONSEN-02", "ONSEN-03"]
                    weights = [0.35, 0.40, 0.25]
                else:
                    available_srvs = ["ONSEN-01", "ONSEN-02"]
                    weights = [0.46, 0.54]

                primary_srv = rng.choices(available_srvs, weights=weights, k=1)[0]

                # Xây dựng danh sách vé chi tiết trong đơn (1 - 5 vé)
                items_spec = []
                adult_count = rng.choices([1, 2, 3, 4], weights=[0.25, 0.45, 0.20, 0.10], k=1)[0]

                # Tách riêng từng dòng CCCD Quảng Trị (quantity = 1 theo ràng buộc OrderItem.clean)
                qt_used_in_order = 0
                if cust.cccd_number and ServicePrice.is_quang_tri_cccd(cust.cccd_number):
                    items_spec.append((primary_srv, "ADULT", 1, cust.cccd_number))
                    qt_used_in_order += 1

                # Thêm người đi cùng có CCCD Quảng Trị (~22% cơ hội)
                while qt_used_in_order < adult_count and rng.random() < 0.22:
                    items_spec.append((primary_srv, "ADULT", 1, random_cccd(rng, True, used_cccds)))
                    qt_used_in_order += 1

                rem_adults = adult_count - qt_used_in_order
                if rem_adults > 0:
                    items_spec.append((primary_srv, "ADULT", rem_adults, None))

                # Thêm trẻ em 1m - 1.4m (~30% đơn)
                if rng.random() < 0.30:
                    c_qty = rng.randint(1, 2)
                    if cust.cccd_number and ServicePrice.is_quang_tri_cccd(cust.cccd_number) and rng.random() < 0.4:
                        items_spec.append((primary_srv, "CHILD", 1, random_cccd(rng, True, used_cccds)))
                        if c_qty > 1:
                            items_spec.append((primary_srv, "CHILD", c_qty - 1, None))
                    else:
                        items_spec.append((primary_srv, "CHILD", c_qty, None))

                # Thêm trẻ em dưới 1m miễn phí (~15% đơn)
                if rng.random() < 0.15:
                    items_spec.append((primary_srv, "INFANT", 1, None))

                # ~12% đơn đặt kết hợp thêm gói Onsen thứ 2
                if len(available_srvs) > 1 and rng.random() < 0.12:
                    second_srv = [s for s in available_srvs if s != primary_srv][0]
                    items_spec.append((second_srv, "ADULT", 1, None))

                # Áp dụng Voucher hợp lệ theo ngày tạo đơn (~28% đơn có voucher)
                chosen_voucher = None
                if rng.random() < 0.28:
                    eligible_vouchers = [
                        v for v in all_vouchers
                        if v.valid_from <= c_date <= v.valid_to and v.used_count < v.usage_limit
                    ]
                    if eligible_vouchers:
                        chosen_voucher = rng.choice(eligible_vouchers)

                # Trạng thái đơn & phương thức thanh toán
                staff_creator = rng.choice(active_receptionists) if channel == "COUNTER" else None
                staff_checker = None
                checked_in_dt = None
                cancel_dt = None
                exchange_dt = None
                add_paid = Decimal("0")

                if channel == "COUNTER":
                    pay_method = rng.choices(["CASH", "BANK_TRANSFER"], weights=[0.58, 0.42], k=1)[0]
                    o_status = "Paid"
                    t_status = "USED"
                    staff_checker = staff_creator
                    checked_in_dt = created_dt
                else:
                    pay_method = "E_WALLET"
                    if is_future:
                        roll_st = rng.random()
                        if roll_st < 0.78:
                            o_status = "Paid"
                            t_status = "UNUSED"
                        elif roll_st < 0.90:
                            # Đã đổi vé 1 lần
                            o_status = "Paid"
                            t_status = "UNUSED"
                            exchange_dt = min(
                                make_aware_dt(ref_today, 15, 0),
                                created_dt + timedelta(hours=rng.randint(6, 48)),
                            )
                            add_paid = Decimal(rng.choice([100000, 150000, 200000, 250000]))
                        elif roll_st < 0.96:
                            o_status = "Cancelled"
                            t_status = "VOID"
                            cancel_dt = min(
                                make_aware_dt(ref_today, 16, 0),
                                created_dt + timedelta(hours=rng.randint(4, 36)),
                            )
                        else:
                            o_status = "New"
                            t_status = "UNUSED"
                    else:
                        # Đơn Online có ngày sử dụng trong quá khứ / hôm nay
                        roll_st = rng.random()
                        if roll_st < 0.76:
                            o_status = "Paid"
                            t_status = "USED"
                            staff_checker = rng.choice(active_receptionists)
                            checked_in_dt = make_aware_dt(v_date, rng.randint(9, 15), rng.randint(0, 59))
                        elif roll_st < 0.85:
                            o_status = "Paid"
                            t_status = "EXPIRED"
                        elif roll_st < 0.94:
                            o_status = "Cancelled"
                            t_status = "VOID"
                            cancel_dt = created_dt + timedelta(hours=rng.randint(3, 48))
                        else:
                            # Đơn đã từng đổi vé rồi đi check-in
                            o_status = "Paid"
                            t_status = "USED"
                            exchange_dt = created_dt + timedelta(hours=rng.randint(4, 24))
                            add_paid = Decimal(rng.choice([120000, 180000, 220000]))
                            staff_checker = rng.choice(active_receptionists)
                            checked_in_dt = make_aware_dt(v_date, rng.randint(9, 14), rng.randint(0, 59))

                build_order_with_items(
                    customer=cust,
                    channel=channel,
                    visit_date=v_date,
                    created_dt=created_dt,
                    items_spec=items_spec,
                    voucher_obj=chosen_voucher,
                    payment_method=pay_method,
                    order_status=o_status,
                    ticket_status=t_status,
                    created_by=staff_creator,
                    checked_in_by=staff_checker,
                    checked_in_at=checked_in_dt,
                    cancel_time=cancel_dt,
                    exchange_time=exchange_dt,
                    additional_paid_amount=add_paid,
                )
                total_created_orders += 1

        # Cập nhật lại used_count thực tế cho từng Voucher
        for v in all_vouchers:
            v.save(update_fields=["used_count"])

        # Tạm ngưng gói Onsen 3 từ tháng 09/2026 theo đúng yêu cầu
        onsen3 = services_map["ONSEN-03"]
        onsen3.service_status = "Inactive"
        onsen3.save(update_fields=["service_status"])

        # ======================================================================
        # 7. ĐỐI SOÁT CUỐI CA (MORNING / EVENING) KHỚP DOANH THU ĐƠN VÉ + CÓ LỆCH CA
        # ======================================================================
        print("[8/8] Tạo dữ liệu đối soát cuối ca (Ca sáng & Ca tối, có ca chênh lệch)...")
        shift_count = 0
        variance_shift_count = 0

        # Đối soát các ngày hoạt động từ 01/06/2026 đến ref_today (mỗi tuần đối soát 4-5 ngày tiêu biểu + 14 ngày gần nhất liên tục)
        cursor_date = date(2026, 6, 1)
        while cursor_date <= ref_today:
            is_recent_14d = (ref_today - cursor_date).days <= 14
            if not is_recent_14d and cursor_date.weekday() not in (0, 2, 4, 5, 6):
                cursor_date += timedelta(days=1)
                continue

            day_orders = list(
                Order.objects.filter(
                    order_status="Paid",
                    created_time__date=cursor_date,
                )
            )
            if not day_orders:
                cursor_date += timedelta(days=1)
                continue

            for idx_s, shift_type in enumerate(["MORNING", "EVENING"]):
                if shift_type == "MORNING":
                    shift_orders = [o for o in day_orders if timezone.localtime(o.created_time).hour < 14]
                    rec_hour = 14
                else:
                    shift_orders = [o for o in day_orders if timezone.localtime(o.created_time).hour >= 14]
                    rec_hour = 21

                if not shift_orders:
                    continue

                cash_rev = sum(
                    (o.total_amount for o in shift_orders if o.payment_method == "CASH"),
                    Decimal("0"),
                )
                non_cash_rev = sum(
                    (o.total_amount for o in shift_orders if o.payment_method != "CASH"),
                    Decimal("0"),
                )

                # Chọn nhân viên lễ tân đứng ca (ưu tiên người tạo đơn trong ca đó)
                creators = [o.created_by for o in shift_orders if o.created_by and o.created_by.role == "RECEPTIONIST" and o.created_by.is_active]
                receptionist = creators[0] if creators else active_receptionists[(cursor_date.toordinal() + idx_s) % len(active_receptionists)]

                # ~16% các ca có thu tiền mặt xuất hiện chênh lệch cuối ca
                if cash_rev > 0 and rng.random() < 0.16:
                    diff = Decimal(rng.choice([-100000, -50000, -20000, 10000, 20000]))
                    actual_cash = max(Decimal("0"), cash_rev + diff)
                    note_text = rng.choice(VARIANCE_NOTES)
                    variance_shift_count += 1
                else:
                    actual_cash = cash_rev
                    note_text = "Khớp quỹ tiền mặt cuối ca."

                shf = ShiftReconciliation.objects.create(
                    receptionist=receptionist,
                    shift_date=cursor_date,
                    shift_type=shift_type,
                    actual_cash=actual_cash,
                    cash_revenue=cash_rev,
                    non_cash_revenue=non_cash_rev,
                    note=note_text,
                )
                ShiftReconciliation.objects.filter(pk=shf.pk).update(
                    reconciled_at=make_aware_dt(cursor_date, rec_hour, rng.randint(5, 35))
                )
                shift_count += 1

            cursor_date += timedelta(days=1)

    # ==========================================================================
    # IN BÁO CÁO TỔNG HỢP RA CONSOLE ĐỂ DỄ DÀNG KIỂM THỬ
    # ==========================================================================
    print("\\n" + "=" * 72)
    print("HOÀN TẤT KHỞI TẠO DỮ LIỆU MÔ PHỎNG!")
    print("=" * 72)
    print(f"- Tài khoản       : {User.objects.count()} (Admin: {User.objects.filter(role='ADMIN').count()}, Lễ tân: {User.objects.filter(role='RECEPTIONIST').count()})")
    print(f"- Khách hàng      : {Customer.objects.count()} khách hàng")
    print(f"- Dịch vụ & Giá   : {Service.objects.count()} gói (Onsen 3: Inactive), {ServicePrice.objects.count()} mức giá, {PriceAuditLog.objects.count()} lịch sử sửa giá")
    print(f"- Voucher         : {Voucher.objects.count()} mã (Active: {Voucher.objects.filter(voucher_status='Active').count()}, Inactive: {Voucher.objects.filter(voucher_status='Inactive').count()})")
    print(f"- Tổng đơn vé     : {Order.objects.count()} đơn ({OrderItem.objects.count()} dòng chi tiết vé)")
    print(f"    + Online      : {Order.objects.filter(channel='ONLINE').count()} đơn")
    print(f"    + Tại quầy    : {Order.objects.filter(channel='COUNTER').count()} đơn")
    print(f"    + Đã check-in : {Order.objects.filter(ticket_status='USED').count()} | Chưa check-in: {Order.objects.filter(order_status='Paid', ticket_status='UNUSED').count()} | Quá hạn: {Order.objects.filter(ticket_status='EXPIRED').count()} | Đã hủy: {Order.objects.filter(order_status='Cancelled').count()} | Đã đổi: {Order.objects.filter(exchange_time__isnull=False).count()}")
    print(f"- Thanh toán      : {PaymentTransaction.objects.count()} giao dịch")
    print(f"- Đối soát ca     : {shift_count} biên bản ca (Có {variance_shift_count} ca chênh lệch tiền mặt)")
    print("-" * 72)
    print("THÔNG TIN ĐĂNG NHẬP TEST NHANH:")
    print("  * Admin   : username = admin      | password = Admin@123")
    print("  * Lễ tân  : username = letan01    | password = Letan@123  (letan01 -> letan04)")
    print("KHÁCH HÀNG TIÊU BIỂU TRA CỨU FULL LUỒNG:")
    print("  * Họ tên  : Nguyễn Minh Anh")
    print("  * SĐT     : 0905123456")
    print("  * Email   : minhanh.test@bangonsen.vn")
    print("  * CCCD QT : 045095001234 (Ưu đãi Quảng Trị)")
    print("  * Mã đơn test nhanh:")
    print("      - ORD-VIP-CANMOD : Online chưa check-in (>48h -> đổi & hủy được)")
    print("      - ORD-VIP-EXCH01 : Online đã đổi 1/1 lần (>48h -> khóa đổi, vẫn hủy được)")
    print("      - ORD-VIP-LESS48 : Online chưa check-in (<48h -> khóa đổi & hủy)")
    print("      - ORD-VIP-USED01 : Online đã check-in")
    print("      - ORD-VIP-EXP001 : Online quá hạn check-in")
    print("      - ORD-VIP-CANC01 : Online đã hủy & hoàn tiền")
    print("      - ORD-VIP-202701 : Online đặt trước năm 2027")
    print("      - ORD-VIP-POS001 : Vé mua tại quầy (POS)")
    print("=" * 72)


class Command(BaseCommand):
    help = "Khởi tạo dữ liệu mô phỏng (Seed Data) hoàn chỉnh cho Bang Onsen Spa & Resort."

    def add_arguments(self, parser):
        parser.add_argument(
            "--no-clear",
            action="store_true",
            help="Không xóa dữ liệu hiện có trước khi seed.",
        )

    def handle(self, *args, **options):
        run_seed(clear_existing=not options["no_clear"])


if __name__ == "__main__":
    run_seed(clear_existing=True)