from django.shortcuts import render
from django.template import RequestContext
from django.contrib import messages
from django.http import HttpResponse
from django.core.files.storage import FileSystemStorage
import os
from datetime import date
import json
from web3 import Web3, HTTPProvider
import gmalg
import pickle
import io
import base64
import numpy as np
import matplotlib.pyplot as plt
import timeit

global username, dept, device
global contract, web3
global userList, sharingList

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
    blockchain_address = 'http://127.0.0.1:9545'
    web3 = Web3(HTTPProvider(blockchain_address))
    web3.eth.defaultAccount = web3.eth.accounts[0]
    compiled_contract_path = 'CrossDomain.json' #CrossDomain contract file
    deployed_contract_address = '0xd374Cb05bd6187D6cF905D7bBD85f2b704fBDD29' #contract address
    with open(compiled_contract_path) as file:
        contract_json = json.load(file)  # load contract info as JSON
        contract_abi = contract_json['abi']  # fetch contract's abi - necessary to call its functions
    file.close()
    contract = web3.eth.contract(address=deployed_contract_address, abi=contract_abi)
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
        userList.append([name, password, phone, email, dept, objecttype])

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
        return render(request, 'UserScreen.html', context)            

def DownloadFileAction(request):
    if request.method == 'GET':
        global vaccineList
        name = request.GET.get('name', False)
        identity = request.GET.get('identity', False)
        decrypted, verify = decryptVerify(name, identity)
        response = HttpResponse(decrypted,content_type='application/force-download')
        response['Content-Disposition'] = 'attachment; filename='+name
        return response

def AccessData(request):
    if request.method == 'GET':
        global username, device, sharingList
        output = '<table border=1 align=center width=100%><tr><th><font size="3" color="black">Subject Name</th><th><font size="3" color="black">Sharing Filename</th>'
        output+='<th><font size="3" color="black">Access Policy Identity</th><th><font size="3" color="black">Trust Verification Code</th><th><font size="3" color="black">Upload Date</th>'
        output+= '<th><font size="3" color="blue">Download File</th></tr>'
        for i in range(len(sharingList)):
            clist = sharingList[i]
            if clist[0] == username or clist[2] == device:
                output += '<tr><td><font size="3" color="black">'+str(clist[0])+'</td><td><font size="3" color="black">'+str(clist[1])+'</td>'
                output += '<td><font size="3" color="black">'+str(clist[2])+'</td>'
                output += '<td><font size="3" color="black">'+str(clist[3])+'</td>'
                output += '<td><font size="3" color="black">'+str(clist[4])+'</td>'
                output+='<td><a href=\'DownloadFileAction?name='+clist[1]+'&identity='+clist[2]+'\'><font size=3 color=blue>Download</font></a></td></tr>'
        output += "</table><br/><br/><br/><br/>"    
        context= {'data':output}
        return render(request, 'UserScreen.html', context) 

def UploadDataAction(request):
    if request.method == 'POST':
        global username, sharingList
        policy = request.POST.get('t1', False)
        data = request.FILES['t2'].read()
        filename = request.FILES['t2'].name
        upload_date = str(date.today())
        zero_trust = signTrust(data, policy, filename)
        msg = contract.functions.createDatasharing(username, filename, policy, zero_trust, upload_date).transact()
        tx_receipt = web3.eth.waitForTransactionReceipt(msg)
        sharingList.append([username, filename, policy, zero_trust, upload_date])
        output = "<font size=3 color=blue>File Uploaded & Sharing with policy = "+policy+"</font><br/>"
        output += "<font size=3 color=blue>Zero Trust SM2 Verification code = "+str(zero_trust)+"</font><br/><br/>"
        output += "Blockchain Sharding Transaction Details "+str(tx_receipt)+"<br/><br/><br/><br/>"
        context= {'data':output}
        return render(request, 'UserScreen.html', context)

def UploadData(request):
    if request.method == 'GET':
       return render(request, 'UploadData.html', {}) 

def ViewData(request):
    if request.method == 'GET':
        global sharingList
        output = '<table border=1 align=center width=100%><tr><th><font size="3" color="black">Subject Name</th><th><font size="3" color="black">Sharing Filename</th>'
        output+='<th><font size="3" color="black">Access Policy Identity</th><th><font size="3" color="black">Trust Verification Code</th><th><font size="3" color="black">Upload Date</th>'
        output+= '</tr>'
        for i in range(len(sharingList)):
            clist = sharingList[i]
            output += '<tr><td><font size="3" color="black">'+str(clist[0])+'</td><td><font size="3" color="black">'+str(clist[1])+'</td>'
            output += '<td><font size="3" color="black">'+str(clist[2])+'</td>'
            output += '<td><font size="3" color="black">'+str(clist[3])+'</td>'
            output += '<td><font size="3" color="black">'+str(clist[4])+'</td></tr>'
        output += "</table><br/><br/><br/><br/>"    
        context= {'data':output}
        return render(request, 'AdminScreen.html', context) 

def ViewUser(request):
    if request.method == 'GET':
        global userList
        output = '<table border=1 align=center width=100%><tr><th><font size="3" color="black">Username (Subject)</th><th><font size="3" color="black">Password</th>'
        output+='<th><font size="3" color="black">Phone No</th><th><font size="3" color="black">Email ID</th><th><font size="3" color="black">Department</th>'
        output+= '<th><font size="3" color="black">Object Type</th></tr>'
        for i in range(len(userList)):
            clist = userList[i]
            output += '<tr><td><font size="3" color="black">'+str(clist[0])+'</td><td><font size="3" color="black">'+str(clist[1])+'</td>'
            output += '<td><font size="3" color="black">'+str(clist[2])+'</td>'
            output += '<td><font size="3" color="black">'+str(clist[3])+'</td>'
            output += '<td><font size="3" color="black">'+str(clist[4])+'</td>'
            output += '<td><font size="3" color="black">'+str(clist[5])+'</td></tr>'
        output += "</table><br/><br/><br/><br/>"    
        context= {'data':output}
        return render(request, 'AdminScreen.html', context)   
        
def AddUser(request):
    if request.method == 'GET':
       return render(request, 'AddUSer.html', {})    

def index(request):
    if request.method == 'GET':
       return render(request, 'index.html', {})    

def UserLogin(request):
    if request.method == 'GET':
       return render(request, 'UserLogin.html', {})

def AdminLogin(request):
    if request.method == 'GET':
       return render(request, 'AdminLogin.html', {})

def UserLoginAction(request):
    if request.method == 'POST':
        global username, dept, device, contract, userList
        username = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        status = "UserLogin.html"
        output = 'Invalid login details'
        for i in range(len(userList)):
            ulist = userList[i]
            if ulist[0] == username and ulist[1] == password:
                dept = ulist[4]
                device = ulist[5]
                status = "UserScreen.html"
                output = 'Welcome '+username
                break           
        context= {'data':output}
        return render(request, status, context)    

def AddUserAction(request):
    if request.method == 'POST':
        global userList
        username = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        phone = request.POST.get('t3', False)
        email = request.POST.get('t4', False)
        dept = request.POST.get('t5', False)
        otype = request.POST.get('t6', False)
        status = "none"
        for i in range(len(userList)):
            user = userList[i]
            if username == user[0]:
                status = "exists"
                break
        if status == "none":
            msg = contract.functions.createUser(username, password, phone, email, dept, otype).transact()
            tx_receipt = web3.eth.waitForTransactionReceipt(msg)
            userList.append([username, password, phone, email, dept, otype])
            context= {'data':'New Subject Details Added to Blockchain with below transaction details<br/><br/>'+str(tx_receipt)}
            return render(request, 'AddUser.html', context)
        else:
            context= {'data':'Given username already exists'}
            return render(request, 'AddUser.html', context)    

def AdminLoginAction(request):
    if request.method == 'POST':
        global username
        username = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        status = "AdminLogin.html"
        output = 'Invalid login details'
        if username == "admin" and password == "admin":
            status = "AdminScreen.html"
            output = 'Welcome '+username
        context= {'data':output}
        return render(request, status, context)



