pragma solidity >= 0.8.11 <= 0.8.11;
pragma experimental ABIEncoderV2;
//CrossDomain solidity code
contract CrossDomain {

    uint public datasharingCount = 0; 
    mapping(uint => datasharing) public datasharingList; 
     struct datasharing
     {
       string subject;
       string filename;
       string policy;
       string zerotrust_hash;
       string upload_date;       
     }
 
   // events 
   event datasharingCreated(uint indexed datasharingId);

  
   //function  to save datasharing details
   function createDatasharing(string memory sub, string memory fname,string memory pol, string memory hash, string memory ud) public {
      datasharingList[datasharingCount] = datasharing(sub, fname, pol, hash, ud);
      emit datasharingCreated(datasharingCount);
      datasharingCount++;
    }

     //get datasharing count
    function getDatasharingCount()  public view returns (uint) {
          return datasharingCount;
    }       

    function getSubject(uint i) public view returns (string memory) {
        datasharing memory s = datasharingList[i];
	return s.subject;
    }

   function getFilename(uint i) public view returns (string memory) {
        datasharing memory s = datasharingList[i];
	return s.filename;
    }

    function getPolicy(uint i) public view returns (string memory) {
        datasharing memory s = datasharingList[i];
	return s.policy;
    }

    function getTrust(uint i) public view returns (string memory) {
        datasharing memory s = datasharingList[i];
	return s.zerotrust_hash;
    }

    function getDate(uint i) public view returns (string memory) {
        datasharing memory s = datasharingList[i];
	return s.upload_date;
    }
       
    uint public userCount = 0; 
    mapping(uint => user) public userList; 
     struct user
     {
       string username;
       string password;
       string phone;      
       string email;
       string dept;
       string objecttype;
     }
 
   // events
 
   event userCreated(uint indexed _userId);
 
  function createUser(string memory _username, string memory _password, string memory phone_no, string memory emailid, string memory dpt, string memory ot) public {
      userList[userCount] = user(_username, _password, phone_no, emailid, dpt, ot);
      emit userCreated(userCount);
      userCount++;
    }

    //get user count
    function getUserCount()  public view returns (uint) {
          return  userCount;
    }

    function getUsername(uint i) public view returns (string memory) {
        user memory usr = userList[i];
	return usr.username;
    }

    function getPassword(uint i) public view returns (string memory) {
        user memory usr = userList[i];
	return usr.password;
    }

    function getObjectType(uint i) public view returns (string memory) {
        user memory usr = userList[i];
	return usr.objecttype;
    }   

    function getEmail(uint i) public view returns (string memory) {
        user memory usr = userList[i];
	return usr.email;
    }   

    function getDepartment(uint i) public view returns (string memory) {
        user memory usr = userList[i];
	return usr.dept;
    }   

    
    function getPhone(uint i) public view returns (string memory) {
        user memory usr = userList[i];
	return usr.phone;
    }   
    string public merkleRoot;

    function storeMerkleRoot(string memory _merkleRoot) public {
        merkleRoot = _merkleRoot;
    }

    function getMerkleRoot() public view returns (string memory) {
    return merkleRoot;
    }
            
}