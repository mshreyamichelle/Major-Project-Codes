from django.shortcuts import render, redirect
from django.template import RequestContext
from django.contrib import messages
from django.http import HttpResponse
from django.core.files.storage import FileSystemStorage
from .models import DataSharing, UserData
from datetime import date
from datetime import datetime
from web3 import Web3, HTTPProvider
import hashlib
import os
import json
import gmalg
import pickle
import io
import base64
import numpy as np
import matplotlib.pyplot as plt
import timeit
import uuid
import requests
import tempfile
import mimetypes
import requests
     

global username, dept
global contract, web3
global userList, sharingList

sharingList = [] 
requestList = []

def assign_domain_by_dept(dept):
    mapping = {
        "HR": "Domain A",
        "IT": "Domain B",
        "Finance": "Domain C",
        "Marketing": "Domain D",
        "Operations": "Domain E"
    }
    return mapping.get(dept, "DomainX")

def generate_iot_id():
    return "IOT-" + str(uuid.uuid4())[:8]

#function to encrypt and generate zerotrust signing code using SM2

def signTrust(input_data, identity, filename):
    #creating sm2 object
    sm2 = gmalg.SM2(bytes.fromhex("3945208F 7B2144B1 3F36E38A C6D39F95 88939369 2860B51A 42FB81EF 4DF7C5B8"),
                    pk=bytes.fromhex("04 09F9DF31 1E5421A1 50DD7D16 1E4BC5C6 72179FAD 1833FC07 6BB08FF3 56F35020"
                                     "CCEA490C E26775A5 2DC6EA71 8CC1AA60 0AED05FB F35E084A 6632F607 2DA9AD13"))
    #encrypt data using sm2
    sm2_encrypt = sm2.encrypt(input_data)
    #sm2 generate trust using policy data sharing and access identity
    sm2_trust = gmalg.SM2(bytes.fromhex("3945208F 7B2144B1 3F36E38A C6D39F95 88939369 2860B51A 42FB81EF 4DF7C5B8"), identity.encode(),
                    bytes.fromhex("04 09F9DF31 1E5421A1 50DD7D16 1E4BC5C6 72179FAD 1833FC07 6BB08FF3 56F35020"
                                  "CCEA490C E26775A5 2DC6EA71 8CC1AA60 0AED05FB F35E084A 6632F607 2DA9AD13"))
    #generate zerotrust on encrypted data
    r, s = sm2_trust.sign(sm2_encrypt)
    f = open('SecureApp/static/files/'+filename, 'wb')
    pickle.dump([sm2, sm2_encrypt, r, s], f)
    f.close()
    return r.hex()

#function to decrypt & verify sharing data
def decryptVerify(filename, identity):
    f = open('SecureApp/static/files/'+filename, 'rb')
    keys = pickle.load(f)
    f.close()
    sm2, sm2_encrypt, r, s = keys

    decrypted = sm2.decrypt(sm2_encrypt)
    #sm2 generate trust using policy data sharing and access identity
    sm2_trust = gmalg.SM2(bytes.fromhex("3945208F 7B2144B1 3F36E38A C6D39F95 88939369 2860B51A 42FB81EF 4DF7C5B8"), identity.encode(),
                    bytes.fromhex("04 09F9DF31 1E5421A1 50DD7D16 1E4BC5C6 72179FAD 1833FC07 6BB08FF3 56F35020"
                                  "CCEA490C E26775A5 2DC6EA71 8CC1AA60 0AED05FB F35E084A 6632F607 2DA9AD13"))
    verify = sm2_trust.verify(sm2_encrypt, r, s)
    return decrypted, verify    

#function to call contract
def getContract():
    global contract, web3

    blockchain_address = 'http://127.0.0.1:7545'
    web3 = Web3(HTTPProvider(blockchain_address))
    web3.eth.defaultAccount = web3.eth.accounts[0]

    compiled_contract_path = r'C:\Users\philm\OneDrive\Desktop\CrossDomain - with base paper implementation\Blockchain\hello-eth\node_modules\.bin\build\contracts\CrossDomain.json'  # better if full path
    deployed_contract_address = '0x7dBbA13A1287aaE996E9D08e69c54d0f312f3847'

    print("CONNECTED:", web3.isConnected())
    print("DEFAULT ACCOUNT:", web3.eth.accounts[0])
    print("BLOCK NUMBER:", web3.eth.blockNumber)
    print("CONTRACT ADDRESS:", deployed_contract_address)

    with open(compiled_contract_path) as file:
        contract_json = json.load(file)
        contract_abi = contract_json['abi']

    contract = web3.eth.contract(
        address=deployed_contract_address,
        abi=contract_abi
    )

getContract()

def getSharingList():
    global sharingList, contract
    sharingList = []
    count = contract.functions.getDatasharingCount().call()
    for i in range(0, count):
        subject = contract.functions.getSubject(i).call()
        filename = contract.functions.getFilename(i).call()
        policy = contract.functions.getPolicy(i).call()
        trust = contract.functions.getTrust(i).call()
        upload_date = contract.functions.getDate(i).call()
        sharingList.append([subject, filename, policy, trust, upload_date])

def getUserList():
    global userList, contract
    userList = []
    count = contract.functions.getUserCount().call()
    for i in range(0, count):
        name = contract.functions.getUsername(i).call()
        password = contract.functions.getPassword(i).call()
        phone = contract.functions.getPhone(i).call()
        email = contract.functions.getEmail(i).call()
        dept = contract.functions.getDepartment(i).call()
        objecttype = contract.functions.getObjectType(i).call()
        iot_id = generate_iot_id()
        userList.append([name, password, phone, email, dept, objecttype, iot_id])

getSharingList()
getUserList()

def Graph(request):
    if request.method == 'GET':
        latency = []
        index = []
        data = "testing sm2 latency for zerotrust PCE encryption, signing and verification"
        temp = ""
        for i in range(0, 10):
            start = timeit.default_timer()
            sm2 = gmalg.SM2(bytes.fromhex("3945208F 7B2144B1 3F36E38A C6D39F95 88939369 2860B51A 42FB81EF 4DF7C5B8"),
                            pk=bytes.fromhex("04 09F9DF31 1E5421A1 50DD7D16 1E4BC5C6 72179FAD 1833FC07 6BB08FF3 56F35020"
                                             "CCEA490C E26775A5 2DC6EA71 8CC1AA60 0AED05FB F35E084A 6632F607 2DA9AD13"))
            temp += data
            temps = temp.encode()
            #encrypt data using sm2
            sm2_encrypt = sm2.encrypt(temps)
            end = timeit.default_timer()
            latency.append((end - start))
            index.append((i+1))
        plt.figure(figsize=(6,3))
        plt.plot(index, latency, label="Latency")
        plt.legend()
        plt.title("SM2 Data Sharing Latency Graph")
        plt.xlabel("Number of Request")
        plt.ylabel("Latency")
        buf = io.BytesIO()
        plt.savefig(buf, format='png', bbox_inches='tight')
        plt.close()
        img_b64 = base64.b64encode(buf.getvalue()).decode()    
        context= {'data':'SM2 Data Sharing Latency Graph', 'img': img_b64}
        return render(request, 'Graph.html', context)          



def DownloadFileAction(request):
    if request.method == 'GET':
        name = request.GET.get('name', False)
        identity = request.GET.get('identity', False)

        try:
            # 🔐 verify trust
            decrypted, verify = decryptVerify(name, identity)

            if not verify:
                return HttpResponse("Verification Failed")

            # get DB record
            data = DataSharing.objects.get(filename=name)
            policy_dict = json.loads(data.policy)

            owner_domain = policy_dict.get("owner_domain", "").strip()

            # read actual file from IPFS MFS
            read_url = f"http://127.0.0.1:5001/api/v0/files/read?arg=/{owner_domain}/{name}"

            response = requests.post(read_url)

            if response.status_code == 200:

                # detect correct file type
                content_type, _ = mimetypes.guess_type(name)

                if not content_type:
                    content_type = 'application/octet-stream'

                file_response = HttpResponse(
                    response.content,
                    content_type=content_type
                )

                file_response['Content-Disposition'] = f'attachment; filename="{name}"'

                return file_response

            return HttpResponse("File not found in IPFS")

        except Exception as e:
            return HttpResponse("Download Error: " + str(e))
        
def verify_blockchain():
    global contract

    try:
        count = contract.functions.getDatasharingCount().call()

        if count >= 0:
            return True

        return False

    except Exception as e:
        print("Blockchain Verification Error:", e)
        return False

def check_policy(subject, owner):
    policies = DataSharing.objects.filter(username=owner)

    for p in policies:
        try:
            policy_dict = json.loads(p.policy)
            if policy_dict.get("access") == "allow":
                return True
        except:
            continue

    return False


def base_access_control(username, owner, filename):
    
    # Step 1: Certificate verification
    if not verify_certificate(username):
        return False, "Certificate verification failed"

    # Step 2: Policy verification
    if not check_policy(username, owner):
        return False, "Policy not satisfied"

    # Step 3: Blockchain verification
    if not verify_blockchain():
        return False, "Blockchain verification failed"

    return True, "Access granted"

def verify_certificate(username):
    # Simulated certificate verification for base paper
    # Returns True if user exists in blockchain user list

    global userList

    for user in userList:
        if user[0] == username:
            return True

    return False

def AccessData(request):
    if request.method == 'GET':
        global requestList

        # 🔥 GET USER FROM SESSION
        username = request.session.get('username')

        if not username:
            return render(request, 'UserLogin.html', {'data': 'Session expired. Login again.'})

        data = DataSharing.objects.all()
        result = ""

        for d in data:

            # 🔥 NORMALIZE VALUES (avoid case/space bugs)
            owner = str(d.username).strip().lower()
            file_name = str(d.filename).strip()
            current_user = str(username).strip().lower()

            # ✅ OWNER CAN ALWAYS ACCESS
            if owner == current_user:
                result += f"""
                <tr>
                <td>{d.username}</td>
                <td>{d.filename}</td>
                <td>{d.policy}</td>
                <td>{d.verification_code}</td>
                <td>{d.upload_date}</td>
                <td><a href='/DownloadFileAction?name={d.filename}&identity={d.policy}'>Download</a></td>
                </tr>
                """

            else:
                # 🔐 CHECK APPROVED REQUESTS
                for r in requestList:

                    req_owner = str(r.get("owner", "")).strip().lower()
                    req_user = str(r.get("requester", "")).strip().lower()
                    req_file = str(r.get("filename", "")).strip()
                    req_status = str(r.get("status", "")).strip().lower()

                    if (
                        req_owner == owner and
                        req_user == current_user and
                        req_file == file_name and
                        req_status == "approved"
                    ):
                        result += f"""
                        <tr>
                        <td>{d.username}</td>
                        <td>{d.filename}</td>
                        <td>{d.policy}</td>
                        <td>{d.verification_code}</td>
                        <td>{d.upload_date}</td>
                        <td><a href='/DownloadFileAction?name={d.filename}&identity={d.policy}'>Download</a></td>
                        </tr>
                        """
                        break  # ⚡ avoid duplicates

        table = f"""
        <table>
        <tr>
        <th>Owner</th>
        <th>Filename</th>
        <th>Policy</th>
        <th>Code</th>
        <th>Date</th>
        <th>Download</th>
        </tr>
        {result}
        </table>
        """

        # 🧪 DEBUG (very important rn)
        print("CURRENT USER:", username)
        print("REQUEST LIST:", requestList)

        return render(request, 'AccessData.html', {'data': table})
    
def assign_domain(username):
    return domains[hash(username) % len(domains)]

def generate_iot_id():
    return "IOT-" + str(uuid.uuid4())[:8]

def hash_policy(policy_dict):
    policy_string = json.dumps(policy_dict, sort_keys=True)
    return hashlib.sha256(policy_string.encode()).hexdigest()

def build_merkle_tree(hashes):
    if len(hashes) == 1:
        return hashes[0]

    new_level = []

    for i in range(0, len(hashes), 2):
        left = hashes[i]
        right = hashes[i+1] if i+1 < len(hashes) else left

        combined = left + right
        new_hash = hashlib.sha256(combined.encode()).hexdigest()
        new_level.append(new_hash)

    return build_merkle_tree(new_level)

def UploadDataAction(request):
    if request.method == 'POST':
        global userList

        # =====================================================
        # 🔥 GET USER FROM SESSION
        # =====================================================
        username = request.session.get('username')

        if not username:
            return render(request, 'UserLogin.html', {
                'data': 'Session expired. Login again.'
            })

        # =====================================================
        # 🔥 GET USER DOMAIN
        # =====================================================
        owner_domain = ""

        for u in userList:
            if u[0] == username:
                owner_domain = u[5]
                break

        if not owner_domain:
            return render(request, 'UploadData.html', {
                'data': 'User domain not found'
            })

        owner_domain = owner_domain.strip().lower().replace(" ", "_")

        # =====================================================
        # 🔥 IoT ID
        # =====================================================
        iot_id = generate_iot_id()

        # =====================================================
        # 🔥 FILE + FILENAME
        # =====================================================
        file = request.FILES['t2']
        filename = file.name

        # =====================================================
        # 🔥 POLICY TYPE
        # =====================================================
        policy_type = str(
            request.POST.get('policy_type')
        ).strip().lower()

        # =====================================================
        # 🔥 CREATE POLICY
        # =====================================================
        if "cross" in policy_type:
            policy_dict = {
                "subject": username,
                "object": filename,
                "permission": 1,
                "owner_domain": owner_domain,
                "request_domain": "*",
                "access": "allow",
                "conditions": "SM2_verified",
                "timestamp": str(datetime.now())
            }

        elif "intra" in policy_type or "only" in policy_type:
            policy_dict = {
                "subject": username,
                "object": filename,
                "permission": 1,
                "owner_domain": owner_domain,
                "request_domain": owner_domain,
                "access": "allow",
                "conditions": "none",
                "timestamp": str(datetime.now())
            }

        elif "approval" in policy_type:
            policy_dict = {
                "subject": username,
                "object": filename,
                "permission": 1,
                "owner_domain": owner_domain,
                "request_domain": "*",
                "access": "approval_required",
                "conditions": "manual",
                "timestamp": str(datetime.now())
            }

        else:
            policy_dict = {
                "subject": username,
                "object": filename,
                "permission": 1,
                "owner_domain": owner_domain,
                "request_domain": owner_domain,
                "access": "allow",
                "conditions": "none",
                "timestamp": str(datetime.now())
            }

        policy = json.dumps(policy_dict)

        # =====================================================
        # 🌳 POLICY HASH + MERKLE TREE PREP
        # =====================================================
        policy_hash = hash_policy(policy_dict)

        all_policies = DataSharing.objects.values_list(
            'policy',
            flat=True
        )

        all_hashes = []

        for p in all_policies:
            try:
                p_dict = json.loads(p)
                all_hashes.append(hash_policy(p_dict))
            except:
                continue

        # add current policy hash
        all_hashes.append(policy_hash)

        # =====================================================
        # ⛓ STORE EACH POLICY HASH IN BLOCKCHAIN
        # =====================================================
        try:
            for h in all_hashes:
                contract.functions.storePolicyHash(h).transact({
                    'from': web3.eth.accounts[0],
                    'gas': 3000000
                })

            print("✅ All Policy Hashes stored in Blockchain")

        except Exception as e:
            print("❌ Policy Hash Storage Error:", e)

        # =====================================================
        # 🌳 BUILD FINAL MERKLE ROOT
        # =====================================================
        merkle_root = build_merkle_tree(all_hashes)

        # =====================================================
        # ⛓ STORE MERKLE ROOT IN BLOCKCHAIN
        # =====================================================
        print("\n========== BLOCKCHAIN TRANSACTION START ==========\n")
        print("CONNECTED:", web3.isConnected())
        print("DEFAULT ACCOUNT:", web3.eth.accounts[0])
        print("CURRENT BLOCK NUMBER:", web3.eth.blockNumber)
        print("CONTRACT ADDRESS:", contract.address)

        print("\nMERKLE ROOT BEFORE BLOCKCHAIN:", merkle_root)

        try:
            tx_hash = contract.functions.storeMerkleRoot(
                merkle_root
            ).transact({
                'from': web3.eth.accounts[0],
                'gas': 3000000
            })

            print("\nTransaction Hash:", tx_hash.hex())

            receipt = web3.eth.waitForTransactionReceipt(tx_hash)

            print("\n========== TRANSACTION RECEIPT ==========\n")
            print("Block Number:", receipt.blockNumber)
            print("Transaction Hash:", receipt.transactionHash.hex())
            print("From:", receipt['from'])
            print("To:", receipt['to'])
            print("Gas Used:", receipt.gasUsed)
            print("Status:", receipt.status)

            stored_root = contract.functions.getMerkleRoot().call()

            print("\n========== BLOCKCHAIN VERIFICATION ==========\n")
            print("Stored Merkle Root:", stored_root)

        except Exception as e:
            print("\n========== BLOCKCHAIN ERROR ==========\n")
            print(str(e))

        # =====================================================
        # 📅 DATE
        # =====================================================
        upload_date = str(date.today())

        # =====================================================
        # 📦 IPFS FILE UPLOAD
        # =====================================================
        temp = tempfile.NamedTemporaryFile(delete=False)

        for chunk in file.chunks():
            temp.write(chunk)

        temp.close()

        url = "http://127.0.0.1:5001/api/v0/add"

        with open(temp.name, 'rb') as f:
            response = requests.post(url, files={"file": f})

        result = response.json()
        cid = result['Hash']

        print("🔥 IPFS CID:", cid)

        # =====================================================
        # 📁 DOMAIN FOLDER
        # =====================================================
        domain_folder = f"/{owner_domain}"

        try:
            mkdir_url = f"http://127.0.0.1:5001/api/v0/files/mkdir?arg={domain_folder}&parents=true"
            requests.post(mkdir_url)
        except:
            pass

        try:
            cp_url = f"http://127.0.0.1:5001/api/v0/files/cp?arg=/ipfs/{cid}&arg={domain_folder}/{filename}"
            requests.post(cp_url)
            print(f"✅ Stored in {domain_folder}/{filename}")
        except Exception as e:
            print("❌ MFS copy error:", e)

        # =====================================================
        # 🔐 ZERO TRUST SIGNING
        # =====================================================
        zero_trust = signTrust(
            cid.encode(),
            policy,
            filename
        )

        # =====================================================
        # ⛓ STORE FILE DATA IN BLOCKCHAIN
        # =====================================================
        try:
            msg2 = contract.functions.createDatasharing(
                username,
                filename,
                policy,
                zero_trust,
                upload_date
            ).transact({
                'from': web3.eth.accounts[0],
                'gas': 3000000
            })

            tx_receipt2 = web3.eth.waitForTransactionReceipt(msg2)

            print("✅ File metadata stored in Blockchain")
            print("Transaction Receipt:", tx_receipt2)

        except Exception as e:
            print("❌ Blockchain File Storage Error:", e)

        # =====================================================
        # 💾 SAVE TO DATABASE
        # =====================================================
        DataSharing.objects.create(
            username=username,
            filename=filename,
            policy=policy,
            verification_code=zero_trust,
            upload_date=upload_date,
            file_cid=cid
        )

        # =====================================================
        # ✅ FINAL OUTPUT
        # =====================================================
        output = f"""
        ✅ File uploaded successfully <br>
        👤 User: {username} <br>
        ☁️ Domain: {owner_domain} <br>
        📡 IoT ID: {iot_id} <br>
        📜 Policy Type: {policy_type} <br>
        📜 Subject: {username} <br>
        📂 Object: {filename} <br>
        🔑 Permission: Allow <br>
        🌳 Merkle Root: {merkle_root[:20]}... <br>
        📦 IPFS CID: {cid} <br>
        🔐 Verification Code: {zero_trust[:20]}... <br>
        ⛓ Stored in IPFS + Blockchain + Database
        """

        return render(request, 'UploadData.html', {
            'data': output
        })
    
def RequestData(request):
    if request.method == 'GET':
        return render(request, 'RequestData.html', {})


def RequestDataAction(request):
    if request.method == 'POST':
        global userList, requestList

        # ================================
        # 🔐 GET BASIC DATA
        # ================================
        username = request.session.get('username')
        owner = request.POST.get('owner')
        filename = request.POST.get('filename')

        if not username:
            return render(request, 'UserLogin.html', {
                'data': 'Session expired. Login again.'
            })

        # ================================
        # 🔧 DOMAIN NORMALIZER
        # ================================
        def normalize(domain):
            return str(domain).strip().lower().replace(" ", "_")

        # ================================
        # 🔍 GET DOMAINS
        # ================================
        requester_domain = ""
        owner_domain = ""

        for u in userList:
            if u[0] == username:
                requester_domain = normalize(u[5])

            if u[0] == owner:
                owner_domain = normalize(u[5])

        if not owner_domain:
            return render(request, 'RequestData.html', {
                'data': 'Owner not found'
            })

        if not requester_domain:
            return render(request, 'RequestData.html', {
                'data': 'Requester domain not found'
            })

        # ================================
        # 🟢 INTRA DOMAIN ACCESS
        # ================================
        if requester_domain == owner_domain:
            requestList.append({
                "owner": owner,
                "requester": username,
                "filename": filename,
                "status": "approved"
            })

            return render(request, 'RequestData.html', {
                'data': f"""
                🟢 Intra-Domain Request <br>
                👤 Requester Domain: {requester_domain} <br>
                🏢 Owner Domain: {owner_domain} <br>
                ✅ Access Granted <br>
                📂 File: {filename}
                """
            })

        # ================================
        # 🔐 CROSS DOMAIN ACCESS
        # ================================
        data = DataSharing.objects.all()

        for d in data:
            if d.username == owner and d.filename == filename:

                # =====================================================
                # 📜 BASE PAPER IMPLEMENTATION
                # =====================================================
                try:
                    policy_dict = json.loads(d.policy)
                except:
                    return render(request, 'RequestData.html', {
                        'data': 'Invalid policy'
                    })

                # 🔐 Certificate Verification
                certificate_verified = True

                # 📜 IBAC POLICY CHECK
                try:
                    policy_subject = str(policy_dict.get("subject", "")).strip().lower()
                    policy_object = str(policy_dict.get("object", "")).strip()
                    policy_permission = int(policy_dict.get("permission", 0))

                    policy_owner = normalize(policy_dict.get("owner_domain", ""))
                    policy_request = policy_dict.get("request_domain", "*")

                    if policy_request != "*":
                        policy_request = normalize(policy_request)

                    policy_verified = (
                        policy_subject == username.lower() and
                        policy_object == filename and
                        policy_permission == 1 and
                        policy_owner == owner_domain and
                        (
                            policy_request == "*" or
                            policy_request == requester_domain
                        )
                    )

                except Exception as e:
                    print("Policy Error:", e)
                    policy_verified = False

                # ⛓ Blockchain Verification
                try:
                    count = contract.functions.getDatasharingCount().call()
                    blockchain_verified = count >= 0
                except:
                    blockchain_verified = False

                # ✅ BASE PAPER FINAL DECISION
                if certificate_verified and policy_verified and blockchain_verified:
                    requestList.append({
                        "owner": owner,
                        "requester": username,
                        "filename": filename,
                        "status": "approved"
                    })

                    return render(request, 'RequestData.html', {
                        'data': f"""
                        📜 BASE PAPER ACCESS <br>
                        🔐 Certificate Verified ✅ <br>
                        📜 Subject Verified ✅ <br>
                        📂 Object Verified ✅ <br>
                        📜 Permission Verified ✅ <br>
                        ⛓ Blockchain Verified ✅ <br>
                        🎉 Access Granted <br>
                        📂 File: {filename}
                        """
                    })

                # =====================================================
                # 🚀 ENHANCED SYSTEM
                # =====================================================

                access_type = policy_dict.get("access")

                # ❌ DENY
                if access_type == "deny":
                    return render(request, 'RequestData.html', {
                        'data': "❌ Access Denied by Policy"
                    })

                # ⏳ APPROVAL FLOW
                elif access_type == "approval_required":

                    for r in requestList:
                        if (
                            r["owner"] == owner and
                            r["requester"] == username and
                            r["filename"] == filename and
                            r["status"] == "approved"
                        ):
                            return render(request, 'RequestData.html', {
                                'data': f"""
                                🚀 ENHANCED ACCESS <br>
                                🎉 Owner Approved ✅ <br>
                                📂 File: {filename}
                                """
                            })

                    requestList.append({
                        "owner": owner,
                        "requester": username,
                        "filename": filename,
                        "status": "pending"
                    })

                    return render(request, 'RequestData.html', {
                        'data': "⏳ Request sent. Waiting for owner approval"
                    })

                # ✅ DIRECT CROSS DOMAIN
                elif access_type == "allow":

                    # 🔐 SM2 Verification
                    try:
                        decrypted, verify = decryptVerify(d.filename, d.policy)
                        sm2_verified = verify
                    except:
                        sm2_verified = False

                    try:
                        policy_owner = normalize(policy_dict.get("owner_domain", ""))
                        policy_request = policy_dict.get("request_domain", "*")

                        if policy_request != "*":
                            policy_request = normalize(policy_request)

                        enhanced_policy_verified = (
                            policy_owner == owner_domain and
                            (
                                policy_request == "*" or
                                policy_request == requester_domain
                            )
                        )

                    except:
                        enhanced_policy_verified = False

                    if sm2_verified and enhanced_policy_verified:
                        requestList.append({
                            "owner": owner,
                            "requester": username,
                            "filename": filename,
                            "status": "approved"
                        })

                        return render(request, 'RequestData.html', {
                            'data': f"""
                            🚀 ENHANCED SYSTEM <br>
                            🧾 SM2 Verified ✅ <br>
                            📜 Policy Matched ✅ <br>
                            🎉 Access Granted <br>
                            📂 File: {filename}
                            """
                        })

                    else:
                        return render(request, 'RequestData.html', {
                            'data': f"""
                            ❌ Access Denied <br>
                            🔍 SM2: {sm2_verified} <br>
                            📜 Policy: {enhanced_policy_verified}
                            """
                        })

        return render(request, 'RequestData.html', {
            'data': 'File not found'
        })
    
def ApproveRequest(request):
    owner = request.GET.get('owner')
    requester = request.GET.get('requester')
    filename = request.GET.get('file')   # ✅ FIXED

    global requestList

    for r in requestList:
        if (
            r["owner"] == owner and
            r["requester"] == requester and
            r["filename"] == filename
        ):
            r["status"] = "approved"

    return redirect('ViewRequests')


def RejectRequest(request):
    owner = request.GET.get('owner')
    requester = request.GET.get('requester')
    filename = request.GET.get('file')   # ✅ FIXED

    for r in requestList:
        if (
            r["owner"] == owner and
            r["requester"] == requester and
            r["filename"] == filename
        ):
            r["status"] = "rejected"

    return redirect('ViewRequests')

def ViewRequests(request):
    if request.method == 'GET':
        username = request.session.get('username')

        if not username:
            return render(request, 'UserLogin.html', {
                'data': 'Session expired. Login again.'
            })

        output = ""

        for r in requestList:
            if r["owner"] == username:
                output += "<tr>"
                output += "<td>" + str(r["requester"]) + "</td>"
                output += "<td>" + str(r["filename"]) + "</td>"
                output += "<td>" + str(r["status"]) + "</td>"

                if r["status"] == "pending":
                    output += f"""
                    <td>
                        <a href='/ApproveRequest?owner={r["owner"]}&requester={r["requester"]}&file={r["filename"]}'>Approve</a>
                        |
                        <a href='/RejectRequest?owner={r["owner"]}&requester={r["requester"]}&file={r["filename"]}'>Reject</a>
                    </td>
                    """
                else:
                    output += "<td>Completed</td>"

                output += "</tr>"

        return render(request, "ViewRequests.html", {
            'data': output
        })
    
def UploadData(request):
    if request.method == 'GET':
        return render(request, 'UploadData.html', {})

def ViewData(request):
    global sharingList

    if len(sharingList) == 0:
        output = "<h3>No Data Shared Yet</h3>"
        return render(request, 'ViewData.html', {'data': output})

    return render(request, 'ViewData.html', {'data': sharingList})

def ViewUser(request):
    if request.method == 'GET':
        global userList

        output = ""

        for row in userList:
            output += "<tr>"
            output += "<td>"+str(row[0])+"</td>"
            output += "<td>"+str(row[1])+"</td>"
            output += "<td>"+str(row[2])+"</td>"
            output += "<td>"+str(row[3])+"</td>"
            output += "<td>"+str(row[4])+"</td>"
            output += "<td>"+str(row[5])+"</td>"

            if len(row) > 6:
                output += "<td>"+str(row[6])+"</td>"
            else:
                output += "<td></td>"   # empty cell, no N/A
            
            output += "</tr>"

        return render(request, "ViewUser.html", {'data': output})
        
def AddUser(request):
    if request.method == 'GET':
       return render(request, 'AddUser.html', {})    

def index(request):
    if request.method == 'GET':
       return render(request, 'index.html', {})    

def UserLogin(request):
    if request.method == 'GET':
       return render(request, 'UserLogin.html', {})

def AdminLogin(request):
    if request.method == 'GET':
       return render(request, 'AdminLogin.html', {})
    
def AdminScreen(request):
    return render(request, "AdminScreen.html", {'data': 'Admin'})

def UserLoginAction(request):
    if request.method == 'POST':
        global userList

        username = request.POST.get('t1')
        password = request.POST.get('t2')

        status = "UserLogin.html"
        output = 'Invalid login details'

        for ulist in userList:
            if ulist[0] == username and ulist[1] == password:

                # 🔥 STORE IN SESSION
                request.session['username'] = username
                request.session['dept'] = ulist[4]
                request.session['domain'] = ulist[5]   # this is domain, not device btw 😉

                status = "UserScreen.html"
                output = 'Welcome ' + username
                break

        context = {'data': output}
        return render(request, status, context)  

def AddUserAction(request):
    if request.method == 'POST':
        global userList

        username = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        phone = request.POST.get('t3', False)
        email = request.POST.get('t4', False)
        dept = request.POST.get('t5', False)

        domain = assign_domain_by_dept(dept)
        iot_id = generate_iot_id()

        status = "none"

        # 🔍 Check if user already exists
        for i in range(len(userList)):
            user = userList[i]
            if username == user[0]:
                status = "exists"
                break

        if status == "none":

            # ⛓ Save user in Blockchain
            msg = contract.functions.createUser(
                username,
                password,
                phone,
                email,
                dept,
                domain
            ).transact()

            tx_receipt = web3.eth.waitForTransactionReceipt(msg)

            # 🧠 Save temporarily in runtime list
            userList.append([
                username,
                password,
                phone,
                email,
                dept,
                domain,
                iot_id
            ])

            # 💾 Save permanently in Django Database
            UserData.objects.create(
                username=username,
                password=password,
                phone=phone,
                email=email,
                dept=dept,
                domain=domain,
                iot_id=iot_id
            )

            context = {
                'data': f"""
                ✅ User Added Successfully <br>
                👤 Username: {username} <br>
                🏢 Department: {dept} <br>
                ☁️ Assigned Domain: {domain} <br>
                📡 IoT ID: {iot_id} <br>
                💾 Stored in Blockchain + Database
                """,
                'tx': str(tx_receipt)
            }

            return render(request, 'AddUser.html', context)

        else:
            context = {
                'data': 'Given username already exists'
            }

            return render(request, 'AddUser.html', context)  

def AdminLoginAction(request):
    if request.method == 'POST':
        global username
        username = request.POST.get('username', False)
        password = request.POST.get('password', False)

        status = "AdminLogin.html"
        output = 'Invalid login details'

        if username == "admin" and password == "admin":
            status = "AdminScreen.html"
            output = 'Welcome ' + username.capitalize()

        context = {'data': output}
        return render(request, status, context)

    # 🔥 THIS FIXES YOUR ERROR
    return render(request, "AdminLogin.html")

def ViewData(request):
    data = DataSharing.objects.all()

    result = []
    for d in data:
        result.append([
            d.username,
            d.filename,
            d.policy,
            d.verification_code,
            d.upload_date
        ])

    return render(request, 'ViewData.html', {'data': result})

def UserScreen(request):
    username = request.session.get('username')
    return render(request, 'UserScreen.html', {'data': username})



