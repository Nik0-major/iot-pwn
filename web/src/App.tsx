import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { MainLayout } from '@/components/layout/MainLayout'
import { Dashboard } from '@/pages/Dashboard'
import { LearningPaths } from '@/pages/LearningPaths'
import { PathDetail } from '@/pages/PathDetail'
import { Practice } from '@/pages/Practice'
import { SkillTree } from '@/pages/SkillTree'
import { Stats } from '@/pages/Stats'
import { Toolbox } from '@/pages/Toolbox'

function App() {
  return (
    <BrowserRouter>
      <MainLayout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/paths" element={<LearningPaths />} />
          <Route path="/paths/:pathId" element={<PathDetail />} />
          <Route path="/practice" element={<Practice />} />
          <Route path="/skill-tree" element={<SkillTree />} />
          <Route path="/stats" element={<Stats />} />
          <Route path="/toolbox" element={<Toolbox />} />
        </Routes>
      </MainLayout>
    </BrowserRouter>
  )
}

export default App
