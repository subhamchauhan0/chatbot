import { useEffect, useState } from 'react'
import './App.css'
import axios from './axios/axios' 

api = ""
function App() {
  const [prompt, changePrompt] = useState("")
  const [threadId, changeThreadId] = useState(1)
  const [chat, changeChat] = useState([])
  const [page, changePage] = useState(1)


  const onClick = (e)=> {
  axios.post('/chat', JSON.stringify(
    {
      "prompt": prompt,
      "thread_id": threadId
    }
  ))
  }

  const GetChat = ()=> {
      getChat()
  }
  
  
  return (
    <>
      <div>

      </div>
      <div>
        <input type="text" onChange={(e) => {changePrompt(e.target.value)}} value = {prompt}/>
        <button onClick={onClick} value= {'click'}/> 
      </div>
    </>
  )
}


