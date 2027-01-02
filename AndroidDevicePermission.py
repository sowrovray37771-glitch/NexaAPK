import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

import nexa
from java import jclass, dynamic_proxy

# NEXA AURA Remote Lock API v1. Preserve get_lock_result() for APK compatibility.
LOCK_API_VERSION = 1

# === BEGIN MANAGED DATA ===
OWNER_USERNAME = 'NexaBrowser'
OWNER_ID = 'owner-root'
ADMIN_SCHEMA_VERSION = 2
POWER_ADMIN_ROLE = "power_admin"
ADMIN_ROLE = "admin"

# Master Trial: checked before any Android ID lookup.
# Keep MASTER_KEY and MASTER_EXPIRY as the global trial settings.
MASTER_KEY = "PREYONKORNEXATRIAL"
MASTER_EXPIRY = "2026-12-24 11:59 PM"

# Demo hierarchy: 5 Power Admins, 10 child Admins, 5 direct Admins, 30 demo devices.
# Add more records to ADMINS as needed. max_admins=None means unlimited child Admins.
# Rename the dictionary key to change a username; keep account_id and parent_id unchanged.
# parent is a display label only. To reassign an Admin, use the GUI or change parent_id.
ADMINS = {'Shakilsms': {'role': 'power_admin',
               'parent': 'NexaBrowser',
               'expiry': '2027-01-15 15:30',
               'max_admins': 5,
               'max_devices': 0,
               'devices': [],
               'account_id': 'acct_f9ae534b18144c7fa6a258e3884c0679',
               'parent_id': 'owner-root'},
 'shakil01': {'role': 'admin',
              'parent': 'Shakilsms',
              'expiry': '2027-01-15 15:30',
              'max_devices': 100,
              'devices': [{'device_id': '06f9cfb176979c79',
                           'date': '2027-01-04',
                           'time': '00:00',
                           'name': '@darkhackersm'},
                          {'device_id': '2bfd3626b9e8458d',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@Harun_305'},
                          {'device_id': '9f3e7203574b4681',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@Gptmama 1'},
                          {'device_id': '2b24abfc1bc8c754',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@GptmamaDevice 2'},
                          {'device_id': '7543dd010e236092',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@GptmamaDevice 3'},
                          {'device_id': 'a816b485a080551d',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@azinur58'},
                          {'device_id': '398de0937461fd73',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@ruhullipu0234'},
                          {'device_id': 'ec8f6ad557e7289b',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@darknessairdrop0'},
                          {'device_id': '3cfee776f12a5e5f',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@darknessairdrop0 2'},
                          {'device_id': '3cd950494579dc4a',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@darknessairdrop0 3'},
                          {'device_id': 'c847c097e3f61c78',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@Jixontin'},
                          {'device_id': '1406141f283f3394',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@PC_clone1000x'},
                          {'device_id': '1c876d4bb9e5fb2e',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@ananto56'},
                          {'device_id': 'b0edf245e9facb65',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@md_hasibuddinrana'},
                          {'device_id': 'cafdfcc4381dbed3',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@abhakimbhuyan'},
                          {'device_id': 'b8d42fcd6c11e7e5',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@abhakimbhuyan 2'},
                          {'device_id': '6e1d21b3d377ace2',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@abhakimbhuyan 3'},
                          {'device_id': '2fb589616c8968db',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@azinur58'},
                          {'device_id': 'b27eb0f86842738f',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@azinur58 3'},
                          {'device_id': 'd3ddb0bd53bbd21f',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@nihad4509 2'},
                          {'device_id': '6cb79332027b8539',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@raikhs65 1'},
                          {'device_id': '9f706d4b9b3bb9de',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@Sallubhai52'},
                          {'device_id': '9da1e26e209d28e0',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@Shorifkhan22222'},
                          {'device_id': '3b9ef9f7efc1d6d2',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@md_hasibuddinrana 2'},
                          {'device_id': '58b1360bf378f816',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@Ashraful99999 1'},
                          {'device_id': '27a2179cb9522a18',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@Ashraful99999 2'},
                          {'device_id': '1c3bcd10a5ce6a11',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@FarhanTanjil75'},
                          {'device_id': '2b3b5cf038d9b5cf',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@Munjurvai 1'},
                          {'device_id': 'b26f71c987f28497',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@Munjurvai 2'},
                          {'device_id': '1ebf3074224bd93e',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@Munjurvai 3'},
                          {'device_id': '861ec254a9a0c5e0',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@PC_clone1000x 2'},
                          {'device_id': '056e9173a13cdb30',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@hridoy007s 1'},
                          {'device_id': '9e43d78136a54e99',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@hridoy007s 2'},
                          {'device_id': '0031a30155ce2042',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@hridoy007s 2'},
                          {'device_id': '18aa5e524eb11d2e',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@safiz1'},
                          {'device_id': 'b69ca34e976406b1',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@aronsaba 1'},
                          {'device_id': '92d947ebc2f5fd20',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@aronsaba 2'},
                          {'device_id': 'da66e91b0a67e31d',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@atikul3505 1'},
                          {'device_id': '9ea06702449690aa',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@atikul3505 2'},
                          {'device_id': '112f18611a5da201',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@atikul3505Device 3'},
                          {'device_id': 'dfc9112a5233f32a',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@Mushfiq3210 1'},
                          {'device_id': 'cd1c69410c915b22',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@Mushfiq3210 2'},
                          {'device_id': 'bc7dbfad02bc4adc',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@Mushfiq3210 1'},
                          {'device_id': '9b66cb3b625c6ad0',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': 'Jahid'},
                          {'device_id': 'ee19a3858350c9fb',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@Leon04khanff'},
                          {'device_id': '4b2e8d7c53ee1fd7',
                           'date': '2027-01-06',
                           'time': '00:00',
                           'name': 'Jahid 2'},
                          {'device_id': 'd007389a3f13b738',
                           'date': '2027-01-06',
                           'time': '00:00',
                           'name': '@darkhackersm 2'},
                          {'device_id': '6fdd9fe496ba2c15',
                           'date': '2027-01-06',
                           'time': '00:00',
                           'name': '@sara_67097'},
                          {'device_id': 'f620ec077b7b74b4',
                           'date': '2027-01-06',
                           'time': '00:00',
                           'name': '@sara_67097 2'},
                          {'device_id': '1815dcaa63ad25be',
                           'date': '2027-01-06',
                           'time': '00:00',
                           'name': '@sara_67097 3'},
                          {'device_id': '52fbcc2db90b6f90',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': 'SHAKIL BRO'},
                          {'device_id': '442b8007ab81225c',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@md_hasibuddinrana'},
                          {'device_id': '5d28593b0738d56e',
                           'date': '2027-01-08',
                           'time': '00:00',
                           'name': '@Tajimul785'},
                          {'device_id': 'a82ebae2eaf1d074',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@hridoy007s5'},
                          {'device_id': 'd5964101181972f7',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@hridoy007s 7'}],
              'account_id': 'acct_2eb818bcbfd348ffb2d5962e72ceeb0f',
              'parent_id': 'acct_f9ae534b18144c7fa6a258e3884c0679'},
 'sakil_admin02': {'role': 'admin',
                   'parent': 'Shakilsms',
                   'expiry': '2026-12-27 15:30',
                   'max_devices': 2,
                   'devices': [],
                   'account_id': 'acct_73a9f5782c1244638c56a28b9ea7e60b',
                   'parent_id': 'acct_f9ae534b18144c7fa6a258e3884c0679'},
 'Rafi': {'role': 'power_admin',
          'parent': 'NexaBrowser',
          'expiry': '2026-12-27 15:30',
          'max_admins': None,
          'max_devices': 0,
          'devices': [],
          'account_id': 'acct_967ed90e59bf490a974bb0b4df831065',
          'parent_id': 'owner-root'},
 'rafi_admin01': {'role': 'admin',
                  'parent': 'Rafi',
                  'expiry': '2026-12-27 15:30',
                  'max_devices': 2,
                  'devices': [{'device_id': 'DEMO000000000006',
                               'date': '2027-01-15',
                               'time': '14:00',
                               'name': 'Rafi Demo Device 2'}],
                  'account_id': 'acct_5d4804d41f6b449a97880fcf8e551159',
                  'parent_id': 'acct_967ed90e59bf490a974bb0b4df831065'},
 'rafi_admin02': {'role': 'admin',
                  'parent': 'Rafi',
                  'expiry': '2026-12-27 15:30',
                  'max_devices': 2,
                  'devices': [{'device_id': 'DEMO000000000007',
                               'date': '2027-01-15',
                               'time': '14:00',
                               'name': 'Rafi Demo Device 1'},
                              {'device_id': 'DEMO000000000008',
                               'date': '2027-01-15',
                               'time': '14:00',
                               'name': 'Rafi Demo Device 2'}],
                  'account_id': 'acct_205b427204f449e48c2f89c4d46314d6',
                  'parent_id': 'acct_967ed90e59bf490a974bb0b4df831065'},
 'Nabil': {'role': 'power_admin',
           'parent': 'NexaBrowser',
           'expiry': '2026-12-27 15:30',
           'max_admins': None,
           'max_devices': 0,
           'devices': [],
           'account_id': 'acct_52cae7e366074d63b5241a83987aa139',
           'parent_id': 'owner-root'},
 'nabil_admin01': {'role': 'admin',
                   'parent': 'Nabil',
                   'expiry': '2026-12-27 15:30',
                   'max_devices': 2,
                   'devices': [{'device_id': 'DEMO000000000009',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Nabil Demo Device 1'},
                               {'device_id': 'DEMO000000000010',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Nabil Demo Device 2'}],
                   'account_id': 'acct_a0111ad2fb084eb39ad9d95a786d9944',
                   'parent_id': 'acct_52cae7e366074d63b5241a83987aa139'},
 'nabil_admin02': {'role': 'admin',
                   'parent': 'Nabil',
                   'expiry': '2026-12-27 15:30',
                   'max_devices': 2,
                   'devices': [{'device_id': 'DEMO000000000011',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Nabil Demo Device 1'},
                               {'device_id': 'DEMO000000000012',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Nabil Demo Device 2'}],
                   'account_id': 'acct_72d7849999a34263ab4119c0da487f63',
                   'parent_id': 'acct_52cae7e366074d63b5241a83987aa139'},
 'Fahim': {'role': 'power_admin',
           'parent': 'NexaBrowser',
           'expiry': '2026-12-27 15:30',
           'max_admins': None,
           'max_devices': 0,
           'devices': [],
           'account_id': 'acct_e9ce278684b844328c8b5b3b31f780b5',
           'parent_id': 'owner-root'},
 'fahim_admin01': {'role': 'admin',
                   'parent': 'Fahim',
                   'expiry': '2026-12-27 15:30',
                   'max_devices': 2,
                   'devices': [{'device_id': 'DEMO000000000013',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Fahim Demo Device 1'},
                               {'device_id': 'DEMO000000000014',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Fahim Demo Device 2'}],
                   'account_id': 'acct_45c2e8edc74a4acb965fda33bf53715a',
                   'parent_id': 'acct_e9ce278684b844328c8b5b3b31f780b5'},
 'fahim_admin02': {'role': 'admin',
                   'parent': 'Fahim',
                   'expiry': '2026-12-27 15:30',
                   'max_devices': 2,
                   'devices': [{'device_id': 'DEMO000000000015',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Fahim Demo Device 1'},
                               {'device_id': 'DEMO000000000016',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Fahim Demo Device 2'}],
                   'account_id': 'acct_ea13cd615f62481dafb5394b9781ad20',
                   'parent_id': 'acct_e9ce278684b844328c8b5b3b31f780b5'},
 'Imran': {'role': 'power_admin',
           'parent': 'NexaBrowser',
           'expiry': '2026-12-27 15:30',
           'max_admins': None,
           'max_devices': 0,
           'devices': [],
           'account_id': 'acct_91680f7f3b2940f99faaf5c13b678d0b',
           'parent_id': 'owner-root'},
 'imran_admin01': {'role': 'admin',
                   'parent': 'Imran',
                   'expiry': '2026-12-27 15:30',
                   'max_devices': 2,
                   'devices': [{'device_id': 'DEMO000000000017',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Imran Demo Device 1'},
                               {'device_id': 'DEMO000000000018',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Imran Demo Device 2'}],
                   'account_id': 'acct_68065e114cca425dab2ce5c888acb51a',
                   'parent_id': 'acct_91680f7f3b2940f99faaf5c13b678d0b'},
 'imran_admin02': {'role': 'admin',
                   'parent': 'Imran',
                   'expiry': '2026-12-27 15:30',
                   'max_devices': 2,
                   'devices': [{'device_id': 'DEMO000000000019',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Imran Demo Device 1'},
                               {'device_id': 'DEMO000000000020',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Imran Demo Device 2'}],
                   'account_id': 'acct_5be1954d320d400391e4e87c83919918',
                   'parent_id': 'acct_91680f7f3b2940f99faaf5c13b678d0b'},
 'sowrov01': {'role': 'admin',
              'parent': 'NexaBrowser',
              'expiry': '2027-12-27 15:30',
              'max_devices': 50,
              'devices': [{'device_id': '410728cb4351e78c',
                           'date': '2027-01-15',
                           'time': '14:00',
                           'name': 'AdminSowrov'},
                          {'device_id': '90eb7e35b11d3cdb',
                           'date': '2027-01-10',
                           'time': '14:00',
                           'name': 'gourango kaka'},
                          {'device_id': '16004e42bc6104e9',
                           'date': '2027-01-15',
                           'time': '14:00',
                           'name': 'polok mama'},
                          {'device_id': 'a6cdfc2d077bbf65',
                           'date': '2027-01-05',
                           'time': '14:00',
                           'name': 'shakil bro admin'},
                          {'device_id': 'f6f58f25f5995556',
                           'date': '2027-01-04',
                           'time': '00:00',
                           'name': 'pabon pal'},
                          {'device_id': 'b1a4fb5da9969ed7',
                           'date': '2027-01-04',
                           'time': '00:00',
                           'name': 'junaid'},
                          {'device_id': '59ac54e70e5d6d61',
                           'date': '2027-01-04',
                           'time': '00:00',
                           'name': 'habiba sakib'},
                          {'device_id': '1f52aecdf6df49f2',
                           'date': '2027-01-04',
                           'time': '00:00',
                           'name': 'meherab sakib'},
                          {'device_id': 'e4261fc633ec1d6b',
                           'date': '2027-01-04',
                           'time': '00:00',
                           'name': 'literagami'},
                          {'device_id': 'd47a189037021361',
                           'date': '2027-01-04',
                           'time': '00:00',
                           'name': 'eamin'},
                          {'device_id': '7bf277021cb1c79c',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@habib47007'},
                          {'device_id': '91bc95da6d9b8f83',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': '@habib47007 2'},
                          {'device_id': 'ba9913bbb0f1d7b2',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': 'sakib bot'},
                          {'device_id': '303b39b6a0855493',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': 'sakibpc'},
                          {'device_id': '0a11152ab19b6661',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': 'sakibpc2'},
                          {'device_id': 'c500eca7ec86fcc6',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': 'habib'},
                          {'device_id': '53c32c54fbe85e17',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': 'eamin'},
                          {'device_id': 'c20c5ca74cb47e03',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': 'robiul'},
                          {'device_id': '4ca3f1929ea75861',
                           'date': '2027-01-05',
                           'time': '00:00',
                           'name': 'robiulpc'},
                          {'device_id': '2e64eb2ee3cef9d8',
                           'date': '2027-01-10',
                           'time': '14:00',
                           'name': 'antor pc'},
                          {'device_id': '3dad1d313d1cef0c',
                           'date': '2026-01-15',
                           'time': '14:00',
                           'name': 'test'},
                          {'device_id': '0206b523354eafe3',
                           'date': '2027-01-06',
                           'time': '14:00',
                           'name': 'afif'},
                          {'device_id': 'dd12358b35cfbbae',
                           'date': '2027-01-06',
                           'time': '00:00',
                           'name': 'ripon abir'},
                          {'device_id': '517c0d18d39b845e',
                           'date': '2027-01-15',
                           'time': '14:00',
                           'name': 'ady roy'},
                          {'device_id': '8dc4af19ac810404',
                           'date': '2027-01-15',
                           'time': '14:00',
                           'name': 'asikur'},
                          {'device_id': '0c9dcbb87af7f7a3',
                           'date': '2027-01-07',
                           'time': '00:00',
                           'name': 'pc clone master1'},
                          {'device_id': 'a1b8cc95895798fc',
                           'date': '2027-01-07',
                           'time': '00:00',
                           'name': 'pc clone master2'},
                          {'device_id': '00f097193db985c6',
                           'date': '2027-01-07',
                           'time': '00:00',
                           'name': 'pc clone master3'},
                          {'device_id': 'd60776a516ace937',
                           'date': '2027-01-07',
                           'time': '00:00',
                           'name': 'pc clone master 4'},
                          {'device_id': 'b272937eb978c7e9',
                           'date': '2027-01-07',
                           'time': '00:00',
                           'name': 'jibon vagna'},
                          {'device_id': '0775c3b6503d5f60',
                           'date': '2027-01-04',
                           'time': '00:00',
                           'name': 'test'},
                          {'device_id': 'aa84c0de2f8cb513',
                           'date': '2027-01-15',
                           'time': '14:00',
                           'name': 'antor'}],
              'account_id': 'acct_0e641fb71a554d7c830fbd76e0f92e70',
              'parent_id': 'owner-root'},
 'direct_admin02': {'role': 'admin',
                    'parent': 'NexaBrowser',
                    'expiry': '2026-12-27 15:30',
                    'max_devices': 2,
                    'devices': [{'device_id': 'DEMO000000000023',
                                 'date': '2027-01-15',
                                 'time': '14:00',
                                 'name': 'Direct Admin 2 Demo Device 1'},
                                {'device_id': 'DEMO000000000024',
                                 'date': '2027-01-15',
                                 'time': '14:00',
                                 'name': 'Direct Admin 2 Demo Device 2'}],
                    'account_id': 'acct_d24cee14609643329a4d9a36bc7579e7',
                    'parent_id': 'owner-root'},
 'direct_admin03': {'role': 'admin',
                    'parent': 'NexaBrowser',
                    'expiry': '2026-12-27 15:30',
                    'max_devices': 2,
                    'devices': [{'device_id': 'DEMO000000000025',
                                 'date': '2027-01-15',
                                 'time': '14:00',
                                 'name': 'Direct Admin 3 Demo Device 1'},
                                {'device_id': 'DEMO000000000026',
                                 'date': '2027-01-15',
                                 'time': '14:00',
                                 'name': 'Direct Admin 3 Demo Device 2'}],
                    'account_id': 'acct_bca96319578843b4ba7cee8c0e6928ed',
                    'parent_id': 'owner-root'},
 'direct_admin04': {'role': 'admin',
                    'parent': 'NexaBrowser',
                    'expiry': '2026-12-27 15:30',
                    'max_devices': 2,
                    'devices': [{'device_id': 'DEMO000000000027',
                                 'date': '2027-01-15',
                                 'time': '14:00',
                                 'name': 'Direct Admin 4 Demo Device 1'},
                                {'device_id': 'DEMO000000000028',
                                 'date': '2027-01-15',
                                 'time': '14:00',
                                 'name': 'Direct Admin 4 Demo Device 2'}],
                    'account_id': 'acct_9ad1888d2260477ab59b8b1aecedbdd4',
                    'parent_id': 'owner-root'},
 'direct_admin05': {'role': 'admin',
                    'parent': 'NexaBrowser',
                    'expiry': '2026-12-27 15:30',
                    'max_devices': 2,
                    'devices': [{'device_id': 'DEMO000000000029',
                                 'date': '2027-01-15',
                                 'time': '14:00',
                                 'name': 'Direct Admin 5 Demo Device 1'},
                                {'device_id': 'DEMO000000000030',
                                 'date': '2027-01-15',
                                 'time': '14:00',
                                 'name': 'Direct Admin 5 Demo Device 2'}],
                    'account_id': 'acct_eb13f0b699cd42b180bd2d8761e4460f',
                    'parent_id': 'owner-root'},
 'shuvo': {'role': 'admin',
           'parent': 'Shakilsms',
           'expiry': '2027-01-16 23:59',
           'max_devices': 10,
           'devices': [],
           'account_id': 'acct_af6f256b0f6a4dceaee5c0ec1c72b1c4',
           'parent_id': 'acct_f9ae534b18144c7fa6a258e3884c0679'},
 'testadmin': {'account_id': 'acct_ff2df4e3e3634f8dac86aa41cf3326a3',
               'parent_id': 'acct_f9ae534b18144c7fa6a258e3884c0679',
               'role': 'admin',
               'parent': 'Shakilsms',
               'expiry': '2027-12-31 23:59',
               'max_devices': 10,
               'devices': []},
 'polok1122': {'account_id': 'acct_0bcd163b107a45e89fe12ca426e6099f',
               'parent_id': 'owner-root',
               'role': 'admin',
               'parent': 'NexaBrowser',
               'expiry': '2027-01-31 23:59',
               'max_devices': 20,
               'devices': []},
 'mehedy04': {'account_id': 'acct_e371f4ade40c49959d1a7b4a84bf7b52',
              'parent_id': 'owner-root',
              'role': 'admin',
              'parent': 'NexaBrowser',
              'expiry': '2027-01-04 00:59',
              'max_devices': 10,
              'devices': [{'device_id': 'fdebe416e93d0d35',
                           'date': '2027-01-04',
                           'time': '00:00',
                           'name': 'mehedy'},
                          {'device_id': '84dabacd1e55fc49',
                           'date': '2027-01-04',
                           'time': '12:00',
                           'name': 'Masud'},
                          {'device_id': 'bbd25e0ad5d7c82c',
                           'date': '2027-01-04',
                           'time': '12:00',
                           'name': 'Sk'},
                          {'device_id': '31f11cb9b3c3e8b8',
                           'date': '2027-01-04',
                           'time': '12:00',
                           'name': 'Romzan'},
                          {'device_id': '3c0a37eb1b7974b6',
                           'date': '2027-01-04',
                           'time': '12:00',
                           'name': 'Tareq'},
                          {'device_id': '16451276d8e19010',
                           'date': '2027-01-04',
                           'time': '12:00',
                           'name': 'Tareq2'},
                          {'device_id': '8a094494c20d4c07',
                           'date': '2027-01-04',
                           'time': '12:00',
                           'name': 'Alif2'},
                          {'device_id': '8525a2211721f768',
                           'date': '2027-01-04',
                           'time': '12:00',
                           'name': 'Alif'},
                          {'device_id': '3c770e4c607266e1',
                           'date': '2027-01-04',
                           'time': '12:00',
                           'name': 'Muayj'},
                          {'device_id': '6e0f97267e0cfa0b',
                           'date': '2027-01-04',
                           'time': '12:00',
                           'name': 'mumu'}]},
 'gourango01': {'account_id': 'acct_a9ee05bf158c4e12996ebad7c6c221f2',
                'parent_id': 'owner-root',
                'role': 'admin',
                'parent': 'NexaBrowser',
                'expiry': '2027-01-10 00:59',
                'max_devices': 20,
                'devices': []},
 'anukul01': {'account_id': 'acct_05a83243dc9d41f0ab8df9c68c7b66d5',
              'parent_id': 'owner-root',
              'role': 'admin',
              'parent': 'NexaBrowser',
              'expiry': '2027-01-31 23:59',
              'max_devices': 20,
              'devices': [{'device_id': 'c5f8e873a3d46f03',
                           'date': '2027-01-08',
                           'time': '14:00',
                           'name': 'master 1'},
                          {'device_id': '28103263517b6e44',
                           'date': '2027-01-08',
                           'time': '14:00',
                           'name': 'master 2'},
                          {'device_id': 'df68d0540a356718',
                           'date': '2027-01-08',
                           'time': '14:00',
                           'name': 'master 3'},
                          {'device_id': '1f2d89df76b49bc8',
                           'date': '2027-01-08',
                           'time': '14:00',
                           'name': 'master 4'},
                          {'device_id': '00f097193db985c6',
                           'date': '2027-01-08',
                           'time': '14:00',
                           'name': 'master 5'}]}}
# === END MANAGED DATA ===

CHANNEL_URL = "https://t.me/auranumberbot"
CONTACT_INFO = (
    "AURA FAMILY\n"
    "Telegram: @NexaSupport134\n"
    "Telegram: @FACEBOOK983\n"
    "Channel: https://t.me/auranumberbot\n"
    "Group: https://t.me/FBID1M"
)
BD_TZ = timezone(timedelta(hours=6))


def get_android_context():
    context = None
    try:
        context = jclass("com.chaquo.python.Python").getPlatform().getApplication()
    except Exception:
        pass
    if context is None:
        context = jclass("android.app.ActivityThread").currentApplication()
    if context is None:
        raise RuntimeError("Unable to access Android context.")
    return context


def get_main_activity():
    try:
        app = get_android_context()
        bridge = app.getClassLoader().loadClass("com.nexabrowse01.app.BrowserBridge")
        field = bridge.getDeclaredField("activityRef")
        field.setAccessible(True)
        ref = field.get(None)
        return ref.get() if ref is not None else None
    except Exception:
        return None


def show_native_alert(title, message):
    activity = get_main_activity()
    if activity is None:
        nexa.gui.alert(title, message)
        return
    Builder = jclass("android.app.AlertDialog$Builder")
    Runnable = jclass("java.lang.Runnable")
    done = threading.Event()
    errors = []

    class ShowAlert(dynamic_proxy(Runnable)):
        def __init__(self):
            super().__init__()
        def run(self):
            try:
                if not activity.isFinishing():
                    (Builder(activity).setTitle(str(title)).setMessage(str(message))
                     .setCancelable(True).setPositiveButton("OK", None).show())
            except Exception as exc:
                errors.append(str(exc))
            finally:
                done.set()

    activity.runOnUiThread(ShowAlert())
    done.wait(3.0)
    if errors:
        print("Native alert error: {}".format(errors[0]))
        nexa.gui.alert(title, message)


def show_native_toast(message):
    activity = get_main_activity()
    if activity is None:
        return
    Toast = jclass("android.widget.Toast")
    Runnable = jclass("java.lang.Runnable")
    done = threading.Event()

    class ShowToast(dynamic_proxy(Runnable)):
        def __init__(self):
            super().__init__()
        def run(self):
            try:
                Toast.makeText(activity, str(message), Toast.LENGTH_SHORT).show()
            except Exception:
                pass
            finally:
                done.set()

    activity.runOnUiThread(ShowToast())
    done.wait(2.0)


def get_android_id():
    context = get_android_context()
    Secure = jclass("android.provider.Settings$Secure")
    value = Secure.getString(context.getContentResolver(), Secure.ANDROID_ID)
    return str(value).strip() if value is not None else ""


def copy_android_id(android_id):
    value = str(android_id).strip()
    if not value:
        print("Android ID copy failed: Android ID is empty.")
        return False
    try:
        context = get_main_activity() or get_android_context()
        Context = jclass("android.content.Context")
        ClipData = jclass("android.content.ClipData")
        Toast = jclass("android.widget.Toast")
        Runnable = jclass("java.lang.Runnable")
        Looper = jclass("android.os.Looper")
        Handler = jclass("android.os.Handler")
        done = threading.Event()
        result = {"ok": False}

        class CopyText(dynamic_proxy(Runnable)):
            def __init__(self):
                super().__init__()
            def run(self):
                try:
                    manager = context.getSystemService(Context.CLIPBOARD_SERVICE)
                    if manager is None:
                        raise RuntimeError("Clipboard service unavailable.")
                    manager.setPrimaryClip(ClipData.newPlainText("Android ID", value))
                    result["ok"] = True
                    Toast.makeText(context, "Android ID copied", Toast.LENGTH_SHORT).show()
                    print("Android ID copied")
                except Exception as exc:
                    print("Android ID copy failed: {}".format(exc))
                finally:
                    done.set()

        task = CopyText()
        main = Looper.getMainLooper()
        current = Looper.myLooper()
        if current is not None and main.equals(current):
            task.run()
        elif not Handler(main).post(task):
            raise RuntimeError("Could not schedule clipboard operation.")
        if not done.wait(5.0):
            print("Android ID copy timed out.")
            return False
        return result["ok"]
    except Exception as exc:
        print("Android ID copy failed: {}".format(exc))
        return False


def open_external_url(url):
    try:
        Intent = jclass("android.content.Intent")
        Uri = jclass("android.net.Uri")
        intent = Intent(Intent.ACTION_VIEW, Uri.parse(url))
        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        get_android_context().startActivity(intent)
    except Exception as exc:
        print("Could not open external link: {}".format(exc))


def get_online_bd_datetime():
    for url in (
        "https://www.google.com/generate_204",
        "https://www.cloudflare.com",
        "https://1.1.1.1",
        "https://www.microsoft.com",
    ):
        try:
            request = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(request, timeout=10) as response:
                header = response.headers.get("Date")
        except urllib.error.HTTPError as error:
            header = error.headers.get("Date") if error.headers else None
        except Exception:
            continue
        if header:
            try:
                value = parsedate_to_datetime(header)
                if value.tzinfo is None:
                    value = value.replace(tzinfo=timezone.utc)
                return value.astimezone(BD_TZ)
            except Exception:
                continue
    return None


def parse_expiry_datetime(value):
    cleaned = " ".join(str(value).strip().upper().split())
    patterns = (
        "%Y-%m-%d %I:%M:%S %p", "%Y-%m-%d %I:%M %p",
        "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d",
    )
    for pattern in patterns:
        try:
            result = datetime.strptime(cleaned, pattern)
            if pattern == "%Y-%m-%d":
                result = result.replace(hour=23, minute=59, second=59)
            return result.replace(tzinfo=BD_TZ)
        except ValueError:
            continue
    raise ValueError("Invalid date/time format: {}".format(value))


def get_device_expiry(device):
    date_text = str(device.get("date", "")).strip()
    time_text = str(device.get("time", "")).strip()
    if not date_text:
        raise ValueError("Device date is missing.")
    return parse_expiry_datetime((date_text + " " + time_text).strip())


def is_valid_admin_parent(admin_name, admin):
    """Resolve parent by permanent ID, never by the mutable display username."""
    account_id = admin.get("account_id")
    parent_id = admin.get("parent_id")
    if not isinstance(account_id, str) or not account_id or account_id == OWNER_ID:
        return False
    if sum(1 for r in ADMINS.values() if isinstance(r, dict) and r.get("account_id") == account_id) != 1:
        return False
    if parent_id == OWNER_ID:
        return True
    parents = [r for r in ADMINS.values() if isinstance(r, dict) and r.get("account_id") == parent_id]
    return (len(parents) == 1 and parent_id != account_id
            and str(parents[0].get("role", "")).strip().lower() == POWER_ADMIN_ROLE
            and parents[0].get("parent_id") == OWNER_ID)


def find_device_records(android_id):
    """Find device assignments belonging to normal Admins only.

    Legacy records without a role are treated as normal Admin records so an
    older flat ADMINS list remains compatible during migration.
    """
    target = str(android_id).strip().lower()
    matches = []
    for admin_name, admin in ADMINS.items():
        if not isinstance(admin, dict):
            continue
        role = str(admin.get("role", ADMIN_ROLE)).strip().lower()
        if role not in (ADMIN_ROLE, "normal_admin"):
            continue
        devices = admin.get("devices", [])
        if not isinstance(devices, list):
            continue
        for device in devices:
            if not isinstance(device, dict):
                continue
            saved_id = str(device.get("device_id", "")).strip().lower()
            if saved_id and saved_id == target:
                matches.append((admin_name, admin, device))
    return matches



def validate_admin_hierarchy():
    """Validate stable account IDs, hierarchy and per-admin device limits."""
    if not isinstance(OWNER_USERNAME, str) or not OWNER_USERNAME.strip():
        raise ValueError("Invalid owner username.")
    seen_ids = {OWNER_ID}
    seen_names = {OWNER_USERNAME.casefold()}
    for username, record in ADMINS.items():
        if not isinstance(username, str) or not username.strip() or not isinstance(record, dict):
            raise ValueError("Invalid Admin record.")
        name = username.strip().casefold()
        aid = record.get("account_id")
        if name in seen_names or not isinstance(aid, str) or not aid or aid in seen_ids:
            raise ValueError("Duplicate or invalid account: {}".format(username))
        seen_names.add(name)
        seen_ids.add(aid)
        parse_expiry_datetime(record.get("expiry", ""))
        role = str(record.get("role", "")).strip().lower()
        devices = record.get("devices", [])
        if role == POWER_ADMIN_ROLE:
            limit = record.get("max_admins")
            if record.get("parent_id") != OWNER_ID or devices or not isinstance(devices, list):
                raise ValueError("Invalid Power Admin: {}".format(username))
            if limit is not None and (type(limit) is not int or limit < 0 or sum(
                    isinstance(r, dict) and r.get("parent_id") == aid for r in ADMINS.values()) > limit):
                raise ValueError("Invalid child Admin limit: {}".format(username))
        elif role in (ADMIN_ROLE, "normal_admin"):
            if not is_valid_admin_parent(username, record):
                raise ValueError("Invalid Admin parent: {}".format(username))
            limit = record.get("max_devices")
            if type(limit) is not int or limit < 0 or not isinstance(devices, list) or len(devices) > limit:
                raise ValueError("Invalid device limit/list: {}".format(username))
            seen_devices = set()
            for device in devices:
                if not isinstance(device, dict):
                    raise ValueError("Invalid device: {}".format(username))
                did = str(device.get("device_id", "")).strip().casefold()
                if not did or did in seen_devices:
                    raise ValueError("Empty or duplicate device within Admin: {}".format(username))
                seen_devices.add(did)
                get_device_expiry(device)
        else:
            raise ValueError("Unknown role: {}".format(username))
    return True


def _result(ok, reason, server_now, expiry=None, access_type=None, message=""):
    data = {
        "api_version": LOCK_API_VERSION,
        "ok": bool(ok),
        "reason_code": reason,
        "server_now_epoch_ms": int(server_now.timestamp() * 1000) if server_now else 0,
        "message": str(message or ""),
    }
    if expiry is not None:
        data["expiry_epoch_ms"] = int(expiry.timestamp() * 1000)
        data["expiry_text"] = expiry.strftime("%Y-%m-%d %I:%M %p (BD)")
    if access_type:
        data["access_type"] = access_type
    return data


def _show_result(data, show_messages, android_id=""):
    if not show_messages:
        return
    code = data["reason_code"]
    message = data.get("message", "").replace("{android_id}", android_id)
    if data["ok"]:
        title = "Trial On" if data.get("access_type") == "trial" else "Subscription On"
        print(message)
        show_native_alert(title, message)
    elif code in ("access_denied", "expired") and android_id:
        copy_android_id(android_id)
        print(message)
        show_native_alert("Access Denied" if code == "access_denied" else "Subscription Expired", message)
        time.sleep(0.3)
        open_external_url(CHANNEL_URL)
    else:
        title = "Connection Error" if code == "network_error" else "Configuration Error" if code == "configuration_error" else "Device Error"
        print(message)
        show_native_alert(title, message)


def get_lock_result(show_messages=False):
    """Stable API v1 used by the APK; returns exact access type and expiry."""
    server_now = get_online_bd_datetime()
    if server_now is None:
        data = _result(False, "network_error", None,
                       message="Internet connection required to verify online date and time.")
        _show_result(data, show_messages)
        return data

    # Trial is checked before Android ID. It applies to every device.
    if str(MASTER_KEY).strip() and str(MASTER_EXPIRY).strip():
        try:
            trial_expiry = parse_expiry_datetime(MASTER_EXPIRY)
        except Exception as exc:
            data = _result(False, "configuration_error", server_now,
                           message="Master expiry configuration error: {}".format(exc))
            _show_result(data, show_messages)
            return data
        if server_now <= trial_expiry:
            android_id = ""
            if show_messages:
                try:
                    android_id = get_android_id()
                except Exception:
                    pass
            formatted = trial_expiry.strftime("%Y-%m-%d %I:%M %p (BD)")
            message = "Trial On\nDate, time: {}".format(formatted)
            if android_id:
                message = "Trial On\nAndroid Id: {}\nDate, time: {}".format(android_id, formatted)
            data = _result(True, "ok", server_now, trial_expiry, "trial", message)
            _show_result(data, show_messages, android_id)
            return data

    try:
        android_id = get_android_id()
    except Exception as exc:
        data = _result(False, "device_error", server_now,
                       message="Unable to read Android ID: {}".format(exc))
        _show_result(data, show_messages)
        return data
    if not android_id:
        data = _result(False, "device_error", server_now, message="Unable to read Android ID.")
        _show_result(data, show_messages)
        return data

    matches = find_device_records(android_id)
    if not matches:
        data = _result(False, "access_denied", server_now,
                       message="Android id: {}\n{}".format(android_id, CONTACT_INFO))
        _show_result(data, show_messages, android_id)
        return data

    active = []
    errors = []
    for admin_name, admin, device in matches:
        try:
            if not is_valid_admin_parent(admin_name, admin):
                raise ValueError("Admin parent/role configuration is invalid.")
            admin_expiry = parse_expiry_datetime(admin.get("expiry", ""))
            device_expiry = get_device_expiry(device)
            # A Power Admin expiry controls its management authority. A child
            # Admin's own expiry and device expiry control device access.
            if server_now <= admin_expiry and server_now <= device_expiry:
                active.append(min(admin_expiry, device_expiry))
        except Exception as exc:
            errors.append("{}: {}".format(admin_name, exc))

    if active:
        effective = max(active)
        formatted = effective.strftime("%Y-%m-%d %I:%M %p (BD)")
        message = "Subscription On\nAndroid Id: {}\nDate, time: {}".format(android_id, formatted)
        data = _result(True, "ok", server_now, effective, "subscription", message)
        _show_result(data, show_messages, android_id)
        return data

    if errors and len(errors) == len(matches):
        data = _result(False, "configuration_error", server_now,
                       message="Subscription configuration error.\n" + "\n".join(errors))
        _show_result(data, show_messages)
        return data

    data = _result(False, "expired", server_now,
                   message="Date is over.\nAndroid id: {}\n{}".format(android_id, CONTACT_INFO))
    _show_result(data, show_messages, android_id)
    return data


def verify_subscription():
    """Manual Aura entry point retaining boolean pass/fail semantics."""
    return bool(get_lock_result(show_messages=True).get("ok"))


if __name__ == "__main__":
    if verify_subscription():
        pass
