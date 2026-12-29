// BG_Shop/Login/Login.js
import { auth, db } from '../Connection/Firebase.js';
import {
  createUserWithEmailAndPassword,
  signInWithEmailAndPassword,
  sendPasswordResetEmail,
  deleteUser,
  signOut,
  onAuthStateChanged
} from 'https://www.gstatic.com/firebasejs/10.14.1/firebase-auth.js';
import {
  doc,
  setDoc,
  getDoc,
  serverTimestamp
} from 'https://www.gstatic.com/firebasejs/10.14.1/firebase-firestore.js';

export function validateRegisterForm({ email, password, ten_kh, dien_thoai }) {
  if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim())) return 'Email không hợp lệ.';
  if (!password || password.length < 6 || !password.trim()) return 'Mật khẩu phải có ít nhất 6 ký tự.';
  if (!ten_kh || ten_kh.trim().length < 2) return 'Vui lòng nhập họ tên hợp lệ.';
  if (dien_thoai && !/^[0-9]{9,11}$/.test(dien_thoai.trim())) {
    return 'Số điện thoại phải gồm 9-11 chữ số.';
  }
  return null;
}

function mapAuthError(code) {
  switch (code) {
    case 'auth/email-already-in-use':
      return 'Email này đã được đăng ký.';
    case 'auth/invalid-email':
      return 'Email không đúng định dạng.';
    case 'auth/weak-password':
      return 'Mật khẩu quá yếu (tối thiểu 6 ký tự).';
    case 'auth/invalid-credential':
    case 'auth/wrong-password':
    case 'auth/user-not-found':
      return 'Email hoặc mật khẩu không đúng.';
    case 'auth/too-many-requests':
      return 'Bạn đã thử quá nhiều lần. Vui lòng thử lại sau ít phút.';
    case 'auth/network-request-failed':
      return 'Không có kết nối mạng. Vui lòng kiểm tra lại.';
    default:
      console.error('Lỗi xác thực:', code);
      return 'Đã xảy ra lỗi. Vui lòng thử lại sau.';
  }
}

export async function registerUser({ email, password, ten_kh, dien_thoai, dia_chi }) {
  const errMsg = validateRegisterForm({ email, password, ten_kh, dien_thoai });
  if (errMsg) throw new Error(errMsg);

  try {
    const userCredential = await createUserWithEmailAndPassword(auth, email.trim(), password);
    const user = userCredential.user;

    try {
    await setDoc(doc(db, 'users', user.uid), {
      ten_kh: ten_kh.trim(),
      email: email.trim(),
      dien_thoai: (dien_thoai || '').trim(),
      dia_chi: (dia_chi || '').trim(),
      role: 'customer',
      created_at: serverTimestamp()
    });
    } catch (err) {
      // Hồ sơ không ghi được thì bỏ luôn tài khoản để hai bên không lệch nhau
      await deleteUser(user);
      throw err;
    }

    return user;
  } catch (err) {
    throw new Error(mapAuthError(err.code));
  }
}

export async function loginUser(email, password) {
  try {
    const userCredential = await signInWithEmailAndPassword(auth, email.trim(), password);
    const user = userCredential.user;
    const userSnap = await getDoc(doc(db, 'users', user.uid));
    const userData = userSnap.exists() ? userSnap.data() : { role: 'customer' };
    return { user, userData };
  } catch (err) {
    throw new Error(mapAuthError(err.code));
  }
}

export async function resetPassword(email) {
  if (!email || !email.includes('@')) throw new Error('Vui lòng nhập email hợp lệ.');
  try {
    await sendPasswordResetEmail(auth, email.trim());
  } catch (err) {
    if (err.code === 'auth/user-not-found') return; // không cho biết email có tồn tại hay không
    throw new Error(mapAuthError(err.code));
  }
}

export async function logoutUser() {
  await signOut(auth);
}

export function watchAuth(callback) {
  return onAuthStateChanged(auth, callback);
}

// --- Điều khiển giao diện ---
const loginForm = document.getElementById('loginForm');
const registerForm = document.getElementById('registerForm');
const forgotForm = document.getElementById('forgotForm');
const cardTitle = document.getElementById('cardTitle');
const headerTitle = document.getElementById('headerTitle');
const authMsg = document.getElementById('authMsg');

function showMsg(text, isError = false) {
  if (!authMsg) return;
  authMsg.textContent = text;
  authMsg.className = 'msg ' + (isError ? 'error' : 'success');
}

function showView(view) {
  loginForm.classList.add('hidden');
  registerForm.classList.add('hidden');
  forgotForm.classList.add('hidden');
  showMsg('');

  if (view === 'login') {
    loginForm.classList.remove('hidden');
    cardTitle.textContent = 'Đăng nhập';
    if (headerTitle) headerTitle.textContent = 'Đăng nhập';
  } else if (view === 'register') {
    registerForm.classList.remove('hidden');
    cardTitle.textContent = 'Đăng ký';
    if (headerTitle) headerTitle.textContent = 'Đăng ký';
  } else if (view === 'forgot') {
    forgotForm.classList.remove('hidden');
    cardTitle.textContent = 'Đặt lại mật khẩu';
    if (headerTitle) headerTitle.textContent = 'Quên mật khẩu';
  }
}

function bindTogglePassword(btnId, inputId) {
  const btn = document.getElementById(btnId);
  const input = document.getElementById(inputId);
  if (!btn || !input) return;

  btn.addEventListener('click', () => {
    const isHidden = input.type === 'password';
    input.type = isHidden ? 'text' : 'password';
    btn.style.color = isHidden ? '#1D356D' : '#52366F';
  });
}

if (loginForm && registerForm && forgotForm) {
  bindTogglePassword('toggleLoginPw', 'loginPassword');
  bindTogglePassword('toggleRegPw', 'regPassword');

  document.getElementById('goToRegister')?.addEventListener('click', (e) => {
    e.preventDefault();
    showView('register');
  });

  document.getElementById('goToLogin')?.addEventListener('click', (e) => {
    e.preventDefault();
    showView('login');
  });

  document.getElementById('btnForgotPw')?.addEventListener('click', () => {
    const currentEmail = document.getElementById('loginEmail').value.trim();
    if (currentEmail) document.getElementById('forgotEmail').value = currentEmail;
    showView('forgot');
  });

  document.getElementById('backToLogin')?.addEventListener('click', (e) => {
    e.preventDefault();
    showView('login');
  });

  loginForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = document.getElementById('btnLogin');
    btn.disabled = true;
    showMsg('Đang đăng nhập...');
    try {
      const email = document.getElementById('loginEmail').value;
      const password = document.getElementById('loginPassword').value;
      const { userData } = await loginUser(email, password);
      showMsg('Đăng nhập thành công!');
      setTimeout(() => {
        if (userData.role === 'admin') {
          window.location.href = '../Admin/Product_admin.php';
        } else {
          window.location.href = '../Select/Select_UI.php';
        }
      }, 600);
    } catch (err) {
      showMsg(err.message, true);
    } finally {
      btn.disabled = false;
    }
  });

  registerForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = document.getElementById('btnRegister');
    btn.disabled = true;
    showMsg('Đang tạo tài khoản...');
    try {
      await registerUser({
        ten_kh: document.getElementById('regName').value,
        email: document.getElementById('regEmail').value,
        dien_thoai: document.getElementById('regPhone').value,
        dia_chi: document.getElementById('regAddress').value,
        password: document.getElementById('regPassword').value
      });
      showMsg('Tạo tài khoản thành công! Đang chuyển hướng...');
      setTimeout(() => {
        window.location.href = '../Select/Select_UI.php';
      }, 800);
    } catch (err) {
      showMsg(err.message, true);
    } finally {
      btn.disabled = false;
    }
  });

  forgotForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = document.getElementById('btnSendReset');
    btn.disabled = true;
    showMsg('Đang gửi email khôi phục...');
    try {
      const email = document.getElementById('forgotEmail').value;
      await resetPassword(email);
      showMsg('Đã gửi liên kết đặt lại mật khẩu nếu email đã đăng ký. Vui lòng kiểm tra hộp thư, kể cả mục Spam.');
    } catch (err) {
      showMsg(err.message, true);
    } finally {
      btn.disabled = false;
    }
  });
}