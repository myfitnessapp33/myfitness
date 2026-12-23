// Bundled into fb.js (one classic script, no outside hosts). Exposes only what adapter.js uses.
// Same as the web version's bundle plus what the Android app needs (initializeAuth, credential sign-in).
import { initializeApp } from "firebase/app";
import {
  getAuth, initializeAuth, indexedDBLocalPersistence, onAuthStateChanged, GoogleAuthProvider, signInWithPopup, signInWithRedirect,
  getRedirectResult, signOut, deleteUser, reauthenticateWithPopup, signInWithCredential, reauthenticateWithCredential
} from "firebase/auth";
import {
  initializeFirestore, persistentLocalCache, persistentMultipleTabManager,
  collection, doc, getDocFromServer, getDocsFromServer, setDoc, deleteDoc,
  onSnapshot, query, limit, terminate, clearIndexedDbPersistence, writeBatch
} from "firebase/firestore";

window.__fb = {
  initializeApp,
  getAuth, initializeAuth, indexedDBLocalPersistence, onAuthStateChanged, GoogleAuthProvider, signInWithPopup, signInWithRedirect,
  getRedirectResult, signOut, deleteUser, reauthenticateWithPopup, signInWithCredential, reauthenticateWithCredential,
  initializeFirestore, persistentLocalCache, persistentMultipleTabManager,
  collection, doc, getDocFromServer, getDocsFromServer, setDoc, deleteDoc,
  onSnapshot, query, limit, terminate, clearIndexedDbPersistence, writeBatch
};
