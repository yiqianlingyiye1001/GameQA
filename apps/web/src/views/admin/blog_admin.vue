<template>
  <div class="main">
    <!-- 单篇文章添加模块 -->
    <div class="main-article">
      <div class="form-item">
        <h3>addArticle</h3>
        <label>category_id</label>
        <select v-model="articleForm.categoryId">
          <option value="">主题：</option>
          <option v-for="c in categories" :key="c.id" :value="c.id">
            {{ c.title }}
          </option>
        </select>
      </div>
      <div class="form-item">
        <label for="title">title</label>
        <input id="title" v-model="articleForm.title" />
      </div>
      <div class="form-item">
        <label for="content">content</label>
        <textarea id="content" v-model="articleForm.content"></textarea>
      </div>
      <div class="form-item">
        <button @click="addArticle">添加</button>
      </div>
    </div>

    <!-- 单篇文章删除模块 -->
    <div class="main-delete">
      <div class="form-item">
        <h3>deleteArticle</h3>
        <label for="id">article_id: </label>
        <select v-model="selectArticleId">
          <option value="">主题</option>
          <option v-for="a in articles" :key="a.id" :value="a.id">
            {{ a.title }}
          </option>
        </select>
        <button @click="deleteArticle(selectArticleId)">delete</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import * as articleApi from '@/api/modules/article'
import * as categoryApi from '@/api/modules/category'

const categories = ref([])
const articles = ref([])
const selectArticleId = ref('')
const articleForm = ref({ categoryId: '', title: '', content: '' })

async function loadAll() {
  try {
    categories.value = await categoryApi.getAll()
  } catch (e) {
    console.error('加载分类失败', e)
  }
  try {
    articles.value = await articleApi.getAll()
  } catch (e) {
    console.error('加载文章失败', e)
  }
}

async function addArticle() {
  if (!articleForm.value.categoryId || !articleForm.value.title || !articleForm.value.content) {
    alert('请填写完整')
    return
  }
  try {
    await articleApi.add(articleForm.value)
    alert('add successful')
    articleForm.value = { categoryId: '', title: '', content: '' }
    await loadAll()
  } catch (e) {
    alert(e.message || 'submit failed')
  }
}

async function deleteArticle(id) {
  if (!id) {
    alert('no id')
    return
  }
  if (!confirm('are you sure?')) return
  try {
    await articleApi.remove(id)
    alert('delete successful')
    await loadAll()
  } catch (e) {
    alert(e.message || 'delete failed')
  }
}

onMounted(loadAll)
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}
.main {
  width: 100%;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 30px;
  padding: 0 20px 40px;
}
.main-delete,
.main-article {
  background: rgba(255, 255, 255, 0.8);
  padding: 28px 32px;
  box-shadow: 0 8px 10px rgba(0, 0, 0, 0.8);
  border-radius: 2%;
}
.form-item {
  margin: 20px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.form-item label {
  font-size: 15px;
  font-weight: 600;
  color: #333;
}
.form-item input,
.form-item select {
  padding: 12px 14px;
  border: 1px solid #e0e0e0;
  border-radius: 10px;
  font-size: 15px;
  transition: all 0.3s ease;
}
.form-item input:focus,
.form-item select:focus {
  border-color: #7c4dff;
  box-shadow: 0 0 0 3px rgba(124, 77, 255, 0.15);
}
.form-item textarea {
  padding: 12px 14px;
  border: 1px solid #e0e0e0;
  border-radius: 10px;
  font-size: 15px;
  transition: all 0.3s ease;
  resize: vertical;
  min-height: 120px;
}
.form-item textarea:focus {
  border-color: #7c4dff;
  box-shadow: 0 0 0 3px rgba(124, 77, 255, 0.15);
  outline: none;
}
.form-item button {
  margin-top: 10px;
  align-self: flex-start;
  padding: 10px 24px;
  border: none;
  border-radius: 8px;
  background: #4a90e2;
  color: #fff;
  cursor: pointer;
}

/* ===== 移动端适配 ===== */
@media (max-width: 800px) {
  /* 收窄留白，让表单在窄屏获得更多可用宽度 */
  .main {
    padding: 0 8px 24px;
    gap: 16px;
  }
  .main-delete,
  .main-article {
    padding: 18px 14px;
  }
  .form-item {
    margin: 12px 0;
  }
  /* 小于 16px 时 iOS 聚焦会自动放大页面 */
  .form-item input,
  .form-item select,
  .form-item textarea {
    font-size: 16px;
  }
  .form-item button {
    align-self: stretch;
    padding: 12px 24px;
  }
}
</style>
